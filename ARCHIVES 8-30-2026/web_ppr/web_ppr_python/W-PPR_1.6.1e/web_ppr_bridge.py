"""
W-PPR 1.6 Web Communications Bridge.
Authenticated outbound WebSocket to the Cloudflare Worker / SQLite Durable Object.
The existing PPR controller-facing API is preserved.
"""
from __future__ import annotations
import json
import os
import queue
import secrets
import threading
import time
from datetime import datetime, timezone
from collections import deque
from urllib.parse import urlparse, urlunparse

try:
    import websocket
except ImportError as exc:
    raise ImportError("W-PPR 1.6 requires websocket-client. Run: python -m pip install -r requirements.txt") from exc

MAX_MESSAGE_CHARS = 4000
MAX_HISTORY = 100
HEARTBEAT_SECONDS = 20.0

def _utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")

def _json_text(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))

class WebPPRBridge:
    """PPR-compatible client for the Cloudflare Worker / Durable Object room."""
    def __init__(self):
        self._lock = threading.RLock()
        self._send_lock = threading.Lock()
        self._events = queue.Queue()
        self._incoming = queue.Queue()
        self._ws = None
        self._reader_thread = None
        self._stop_event = threading.Event()
        self._endpoint = None
        self._password = None
        self._room_open = False
        self._opening = False
        self._intentional_close = False
        self._recipients = ["Cozmo", "Broadcast"]
        self._history = deque(maxlen=MAX_HISTORY)

    @property
    def active(self):
        with self._lock:
            return bool(self._room_open and self._ws is not None)

    @property
    def endpoint(self):
        with self._lock:
            return self._endpoint

    def _worker_config_path(self):
        root = os.environ.get("LOCALAPPDATA") or os.path.join(os.path.expanduser("~"), "AppData", "Local")
        return os.path.join(root, "QuackSink", "W-PPR", "cloudflare_worker_bridge.json")

    def _read_worker_config(self):
        path = self._worker_config_path()
        if not os.path.isfile(path):
            return {}
        try:
            with open(path, "r", encoding="utf-8") as handle:
                value = json.load(handle)
        except Exception as exc:
            raise RuntimeError("The local Worker Bridge settings could not be read: " + str(exc)) from exc
        if not isinstance(value, dict):
            raise RuntimeError("The local Worker Bridge settings file is invalid.")
        return value

    def get_worker_settings(self):
        data = self._read_worker_config()
        url = str(data.get("worker_url") or "").strip().rstrip("/")
        secret = str(data.get("host_secret") or "").strip()
        return {"configured": bool(url and secret), "worker_url": url, "secret_saved": bool(secret)}

    def configure_worker_bridge(self, worker_url, host_secret=""):
        raw = str(worker_url or "").strip()
        if not raw:
            raise ValueError("Enter the Cloudflare backend Worker URL.")
        if "://" not in raw:
            raw = "https://" + raw
        parsed = urlparse(raw)
        if parsed.scheme.lower() != "https" or not parsed.netloc:
            raise ValueError("Enter the HTTPS Worker URL, such as https://w-ppr-bridge.example.workers.dev.")
        if parsed.username or parsed.password or parsed.path not in ("", "/") or parsed.query or parsed.fragment:
            raise ValueError("Enter only the Worker origin; do not include credentials, a path, query, or fragment.")
        worker_url = urlunparse(("https", parsed.netloc.lower(), "", "", "", "")).rstrip("/")
        previous = self._read_worker_config()
        secret = "".join(str(host_secret or "").split()) or str(previous.get("host_secret") or "").strip()
        if len(secret) < 32:
            raise ValueError("HOST_SECRET is missing or too short. Configure it on Cloudflare and paste the same value here.")
        path = self._worker_config_path()
        os.makedirs(os.path.dirname(path), exist_ok=True)
        temp = path + ".tmp"
        with open(temp, "w", encoding="utf-8") as handle:
            json.dump({"worker_url":worker_url,"host_secret":secret,
                       "transport":"cloudflare-worker-durable-object"}, handle, indent=2)
        os.replace(temp, path)
        try:
            os.chmod(path, 0o600)
        except OSError:
            pass
        return {"worker_url":worker_url, "settings_path":path}

    def _send(self, payload, ws=None):
        with self._lock:
            target = ws or self._ws
            active = self._room_open or self._opening
        if target is None or not active:
            return False
        try:
            with self._send_lock:
                target.send(_json_text(payload), opcode=websocket.ABNF.OPCODE_TEXT)
            return True
        except Exception:
            return False

    def open_room(self):
        config = self._read_worker_config()
        worker_url = str(config.get("worker_url") or "").strip().rstrip("/")
        host_secret = str(config.get("host_secret") or "").strip()
        if not worker_url or len(host_secret) < 32:
            raise RuntimeError(
                "Cloudflare Worker Bridge is not configured.\n\n"
                "1. Deploy the W-PPR 1.6 Worker.\n"
                "2. Set its HOST_SECRET using: npx wrangler secret put HOST_SECRET\n"
                "3. Click WORKER SETUP and save the Worker URL and same secret."
            )
        with self._lock:
            if self._room_open or self._opening:
                raise RuntimeError("Web Comms is already open or is still opening.")
            self._opening = True
            self._intentional_close = False
            self._stop_event.clear()
            self._endpoint = worker_url
            self._password = secrets.token_urlsafe(18)
            password = self._password

        ws = None
        try:
            parsed = urlparse(worker_url)
            ws_url = urlunparse(("wss", parsed.netloc, "/host", "", "", ""))
            ws = websocket.create_connection(
                ws_url, timeout=15,
                header=["Authorization: Bearer " + host_secret],
                enable_multithread=True, suppress_origin=True
            )
            ws.settimeout(1.0)
            ws.send(_json_text({"type":"host_init","password":password,
                                "recipients":list(self._recipients)}),
                    opcode=websocket.ABNF.OPCODE_TEXT)
            deadline = time.monotonic() + 15.0
            ready = False
            while time.monotonic() < deadline:
                try:
                    raw = ws.recv()
                except websocket.WebSocketTimeoutException:
                    continue
                if raw is None:
                    break
                try:
                    message = json.loads(raw)
                except Exception:
                    continue
                if message.get("event") == "host_ready":
                    ready = True
                    break
                if message.get("event") in ("error","closed"):
                    raise RuntimeError(str(message.get("message") or "Worker rejected the host connection."))
            if not ready:
                raise RuntimeError("Worker did not complete the host handshake. Check the deployment, HOST_SECRET and Durable Object binding.")
            with self._lock:
                self._ws = ws
                self._room_open = True
                self._opening = False
                self._reader_thread = threading.Thread(target=self._reader_loop,args=(ws,),
                    daemon=True,name="W-PPR-Cloudflare-Worker-Bridge")
                self._reader_thread.start()
            return {"endpoint":worker_url,"password":password}
        except Exception as exc:
            with self._lock:
                self._opening = False
                self._room_open = False
                self._ws = None
                self._endpoint = None
                self._password = None
            if ws is not None:
                try: ws.close()
                except Exception: pass
            raise RuntimeError("Could not open W-PPR Web Comms through the Cloudflare Worker.\n\n" + str(exc)) from exc

    def _reader_loop(self, ws):
        next_heartbeat = time.monotonic() + HEARTBEAT_SECONDS
        failure = None
        try:
            while not self._stop_event.is_set():
                if time.monotonic() >= next_heartbeat:
                    if not self._send({"type":"host_ping"},ws=ws):
                        raise ConnectionError("The Worker heartbeat could not be sent.")
                    next_heartbeat = time.monotonic() + HEARTBEAT_SECONDS
                try:
                    raw = ws.recv()
                except websocket.WebSocketTimeoutException:
                    continue
                if raw is None:
                    raise ConnectionError("The Worker closed the host WebSocket.")
                try:
                    event = json.loads(raw)
                except Exception:
                    continue
                kind = event.get("event")
                if kind == "host_pong":
                    continue
                if kind == "guest_joined":
                    self._events.put({"kind":"guest_joined","name":event.get("name") or "Guest",
                        "client_id":event.get("client_id") or "","guest_count":event.get("guest_count",1)})
                elif kind == "guest_left":
                    self._events.put({"kind":"guest_left","name":event.get("name") or "Guest",
                        "client_id":event.get("client_id") or ""})
                elif kind == "join_rejected":
                    self._events.put({"kind":"join_rejected","name":event.get("name") or "Guest",
                        "reason":event.get("reason") or "unknown"})
                elif kind == "guest_message":
                    self._incoming.put({"sender":event.get("sender") or "Guest",
                        "client_id":event.get("client_id") or "","target":"PPR",
                        "text":str(event.get("text") or "")[:MAX_MESSAGE_CHARS],
                        "timestamp":event.get("timestamp") or _utc_now()})
                elif kind == "error":
                    self._events.put({"kind":"bridge_error","message":str(event.get("message") or "Worker bridge error.")})
                elif kind == "host_closed":
                    failure = "The room was closed by the Worker."
                    break
        except Exception as exc:
            if not self._stop_event.is_set():
                failure = str(exc)
        finally:
            with self._lock:
                intentional = self._intentional_close or self._stop_event.is_set()
                if self._ws is ws:
                    self._ws = None
                    self._room_open = False
                    self._endpoint = None
                    self._password = None
            try: ws.close()
            except Exception: pass
            if not intentional:
                self._events.put({"kind":"bridge_disconnected",
                    "message":failure or "The Worker WebSocket ended unexpectedly."})

    def close_room(self):
        with self._lock:
            ws = self._ws
            was_active = self._room_open or self._opening
            self._intentional_close = True
            self._stop_event.set()
            self._room_open = False
            self._opening = False
            self._password = None
            self._endpoint = None
            self._ws = None
        if ws is not None:
            try:
                with self._send_lock:
                    ws.send(_json_text({"type":"close_room"}),opcode=websocket.ABNF.OPCODE_TEXT)
            except Exception: pass
            try: ws.close()
            except Exception: pass
        self._history.clear()
        while True:
            try: self._incoming.get_nowait()
            except queue.Empty: break
        if was_active:
            self._events.put({"kind":"room_closed","timestamp":_utc_now()})

    def set_recipients(self, recipients):
        cleaned, seen = [], set()
        for item in recipients or []:
            label = str(item).strip()[:48]
            folded = label.casefold()
            if label and folded not in seen:
                seen.add(folded)
                cleaned.append(label)
        if not any(x.casefold()=="cozmo" for x in cleaned): cleaned.insert(0,"Cozmo")
        if not any(x.casefold()=="broadcast" for x in cleaned): cleaned.insert(1,"Broadcast")
        with self._lock:
            self._recipients = cleaned
            active = self._room_open
        if active: self._send({"type":"recipients","recipients":cleaned})

    def publish_message(self, text):
        return False

    def record_public_history(self, sender, text):
        clean = str(text or "").strip()
        if not clean: return
        event = {"event":"message","id":secrets.token_hex(16),"timestamp":_utc_now(),
                 "sender":str(sender or "PPR"),"target":"Broadcast",
                 "text":clean[:MAX_MESSAGE_CHARS],"origin":"ppr"}
        self._history.append(event)
        if self.active: self._send({"type":"history","message":event})

    def send_to_guest(self, client_id, text):
        client_id = str(client_id or "").strip()
        clean = str(text or "").strip()
        if not client_id or not clean or not self.active: return False
        event = {"event":"message","id":secrets.token_hex(16),"timestamp":_utc_now(),
                 "sender":"PPR","target":"Private" if clean.startswith("[Targeted from ") else "Broadcast",
                 "text":clean[:MAX_MESSAGE_CHARS],"origin":"ppr"}
        return self._send({"type":"deliver","client_id":client_id,"message":event})

    def drain_incoming(self):
        result = []
        while True:
            try: result.append(self._incoming.get_nowait())
            except queue.Empty: break
        return result

    def drain_events(self):
        result = []
        while True:
            try: result.append(self._events.get_nowait())
            except queue.Empty: break
        return result
