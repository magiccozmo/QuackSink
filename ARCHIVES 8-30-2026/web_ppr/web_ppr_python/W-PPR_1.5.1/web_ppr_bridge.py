"""
W-PPR 1.4 Web Communications Bridge
Local-only WebSocket room exposed through a persistent remotely-managed Cloudflare Tunnel.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import queue
import re
import secrets
import shutil
import socket
import struct
import subprocess
import threading
import time
import uuid
import urllib.parse
from collections import deque
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

MAX_FRAME_BYTES = 64 * 1024
MAX_MESSAGE_CHARS = 4000
MAX_GUESTS = 25
MAX_HISTORY = 100
MAX_MESSAGES_PER_MINUTE = 60
MIN_MESSAGE_INTERVAL = 0.45
WEBSOCKET_GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"
DEFAULT_NAMED_TUNNEL_PORT = 8765
ANSI_RE = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")


def _find_cloudflared_executable():
    """Find cloudflared from PATH or common Windows installation folders."""
    for command in ("cloudflared", "cloudflared.exe"):
        located = shutil.which(command)
        if located and os.path.isfile(located):
            return os.path.abspath(located)

    candidates = []
    program_files_x86 = os.environ.get("ProgramFiles(x86)") or r"C:\Program Files (x86)"
    program_files = os.environ.get("ProgramW6432") or os.environ.get("ProgramFiles") or r"C:\Program Files"
    local_app_data = os.environ.get("LOCALAPPDATA")
    user_profile = os.environ.get("USERPROFILE")

    for root in (program_files_x86, program_files):
        if root:
            candidates.append(os.path.join(root, "cloudflared", "cloudflared.exe"))
    if local_app_data:
        candidates.extend([
            os.path.join(local_app_data, "cloudflared", "cloudflared.exe"),
            os.path.join(local_app_data, "Programs", "cloudflared", "cloudflared.exe")
        ])
    if user_profile:
        candidates.extend([
            os.path.join(user_profile, "cloudflared.exe"),
            os.path.join(user_profile, "bin", "cloudflared.exe")
        ])

    seen = set()
    for candidate in candidates:
        normalized = os.path.abspath(os.path.expandvars(os.path.expanduser(candidate)))
        key = os.path.normcase(normalized)
        if key in seen:
            continue
        seen.add(key)
        if os.path.isfile(normalized):
            return normalized
    return None


def _utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def _safe_name(value):
    text = re.sub(r"[\x00-\x1f\x7f]", "", str(value or "").strip())
    return text[:32].strip() or "Guest"


def _read_exact(stream, count):
    chunks = []
    remaining = count
    while remaining:
        chunk = stream.read(remaining)
        if not chunk:
            raise ConnectionError("WebSocket peer disconnected.")
        chunks.append(chunk)
        remaining -= len(chunk)
    return b"".join(chunks)


def _make_frame(payload, opcode=1):
    length = len(payload)
    first = bytes((0x80 | (opcode & 0x0F),))
    if length < 126:
        header = first + bytes((length,))
    elif length <= 0xFFFF:
        header = first + bytes((126,)) + struct.pack("!H", length)
    else:
        header = first + bytes((127,)) + struct.pack("!Q", length)
    return header + payload


def _send_json(client, payload):
    data = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    with client["send_lock"]:
        client["sock"].sendall(_make_frame(data, 1))


def _read_ws_message(stream):
    first, second = _read_exact(stream, 2)
    opcode = first & 0x0F
    length = second & 0x7F
    masked = bool(second & 0x80)
    if length == 126:
        length = struct.unpack("!H", _read_exact(stream, 2))[0]
    elif length == 127:
        length = struct.unpack("!Q", _read_exact(stream, 8))[0]
    if length > MAX_FRAME_BYTES:
        raise ValueError("Frame exceeds the allowed size.")
    if not masked:
        raise ValueError("Browser WebSocket frames must be masked.")
    mask = _read_exact(stream, 4)
    payload = bytearray(_read_exact(stream, length))
    for i in range(length):
        payload[i] ^= mask[i % 4]
    if opcode not in (0, 1, 8, 9, 10):
        raise ValueError("Unsupported WebSocket opcode.")
    if opcode in (0, 1) and not (first & 0x80):
        raise ValueError("Fragmented WebSocket messages are not supported.")
    if opcode == 0:
        raise ValueError("Unexpected continuation frame.")
    return opcode, bytes(payload)


class _LocalWebSocketServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True
    block_on_close = False


class _BridgeRequestHandler(BaseHTTPRequestHandler):
    server_version = "W-PPR-Bridge/1.1"
    protocol_version = "HTTP/1.1"

    @property
    def manager(self):
        return self.server.manager

    def log_message(self, _format, *_args):
        pass

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path == "/health":
            body = json.dumps({
                "ok": True,
                "service": "w-ppr-web-comms",
                "active": self.manager.active,
                "websocket_path": "/ws"
            }).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if path != "/ws":
            self.send_error(404, "Not found")
            return

        upgrade = self.headers.get("Upgrade", "").lower()
        connection = self.headers.get("Connection", "").lower()
        key = self.headers.get("Sec-WebSocket-Key", "").strip()
        version = self.headers.get("Sec-WebSocket-Version", "")
        if upgrade != "websocket" or "upgrade" not in connection or not key or version != "13":
            self.send_error(400, "A WebSocket version 13 upgrade is required.")
            return

        accept = base64.b64encode(
            hashlib.sha1((key + WEBSOCKET_GUID).encode("ascii")).digest()
        ).decode("ascii")
        response = (
            "HTTP/1.1 101 Switching Protocols\r\n"
            "Upgrade: websocket\r\n"
            "Connection: Upgrade\r\n"
            f"Sec-WebSocket-Accept: {accept}\r\n\r\n"
        ).encode("ascii")
        try:
            self.connection.sendall(response)
        except OSError:
            return
        self.close_connection = True
        self.manager.serve_websocket(self.connection, self.rfile)


class WebPPRBridge:
    """Owns the private room, guest sockets, password, and named Cloudflare Tunnel connector."""

    def __init__(self):
        self._lock = threading.RLock()
        self._clients_lock = threading.RLock()
        self._clients = {}
        self._history = deque(maxlen=MAX_HISTORY)
        self._incoming = queue.Queue()
        self._events = queue.Queue()
        self._server = None
        self._server_thread = None
        self._tunnel_process = None
        self._tunnel_thread = None
        self._endpoint_event = threading.Event()
        self._endpoint = None
        self._password = None
        self._room_open = False
        self._opening = False
        self._recipients = ["Cozmo", "Broadcast"]
        self._cloudflared_output = deque(maxlen=60)
        self._active_tunnel_token = None

    @property
    def active(self):
        with self._lock:
            return bool(self._room_open)

    @property
    def endpoint(self):
        with self._lock:
            return self._endpoint

    def _named_tunnel_config_path(self):
        """Return a per-user settings path outside the repository and session archives."""
        root = os.environ.get("LOCALAPPDATA")
        if not root:
            root = os.path.join(os.path.expanduser("~"), "AppData", "Local")
        return os.path.join(root, "QuackSink", "W-PPR", "cloudflare_named_tunnel.json")

    def _read_named_tunnel_config(self):
        path = self._named_tunnel_config_path()
        if not os.path.isfile(path):
            return {}
        try:
            with open(path, "r", encoding="utf-8") as handle:
                data = json.load(handle)
        except Exception as exc:
            raise RuntimeError(
                "The local Named Tunnel settings file could not be read: " + str(exc)
            ) from exc
        if not isinstance(data, dict):
            raise RuntimeError("The local Named Tunnel settings file is invalid.")
        return data

    def get_named_tunnel_settings(self):
        """Return safe setup status; never return the saved tunnel token to the UI."""
        data = self._read_named_tunnel_config()
        hostname = str(data.get("hostname") or "").strip().lower()
        token = str(data.get("token") or "").strip()
        port = data.get("local_port", DEFAULT_NAMED_TUNNEL_PORT)
        try:
            port = int(port)
        except (TypeError, ValueError):
            port = DEFAULT_NAMED_TUNNEL_PORT
        return {
            "configured": bool(hostname and token),
            "hostname": hostname,
            "local_port": port
        }

    def configure_named_tunnel(self, hostname, token=""):
        """Save a remotely-managed Tunnel hostname/token outside the repo and archives."""
        raw_host = str(hostname or "").strip()
        if "://" in raw_host:
            parsed = urllib.parse.urlparse(raw_host)
            if parsed.scheme.lower() not in ("http", "https") or parsed.path not in ("", "/") or parsed.query or parsed.fragment:
                raise ValueError("Enter only a hostname, such as ppr.example.com, not a URL or path.")
            raw_host = parsed.netloc
        hostname = raw_host.strip().rstrip(".").lower()
        if ":" in hostname or "/" in hostname or "@" in hostname:
            raise ValueError("Enter a hostname only. Do not include a port, path, or credentials.")
        labels = hostname.split(".")
        if len(labels) < 2 or len(hostname) > 253:
            raise ValueError("The public hostname must be a full domain name, such as ppr.example.com.")
        label_re = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$")
        if any(not label_re.fullmatch(label) for label in labels):
            raise ValueError("That hostname contains invalid characters.")

        previous = self._read_named_tunnel_config()
        cleaned_token = "".join(str(token or "").split())
        if not cleaned_token:
            cleaned_token = str(previous.get("token") or "").strip()
        if len(cleaned_token) < 80:
            raise ValueError(
                "The Cloudflare Tunnel token is missing or looks incomplete. "
                "Copy the complete token from the tunnel's Cloudflare dashboard. "
                "Leave the token box blank only when a token is already saved on this PC."
            )

        path = self._named_tunnel_config_path()
        os.makedirs(os.path.dirname(path), exist_ok=True)
        payload = {
            "hostname": hostname,
            "token": cleaned_token,
            "local_port": DEFAULT_NAMED_TUNNEL_PORT,
            "transport": "remotely-managed"
        }
        temporary = path + ".tmp"
        with open(temporary, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2)
        os.replace(temporary, path)
        try:
            os.chmod(path, 0o600)
        except OSError:
            pass
        return {
            "hostname": hostname,
            "local_port": DEFAULT_NAMED_TUNNEL_PORT,
            "settings_path": path
        }

    def open_room(self):
        settings = self.get_named_tunnel_settings()
        if not settings["configured"]:
            raise RuntimeError(
                "Named Cloudflare Tunnel is not configured yet.\n\n"
                "1. Create a remotely-managed Cloudflare Tunnel in your dashboard.\n"
                "2. Add a Published Application route for your public hostname to "
                "HTTP://127.0.0.1:8765.\n"
                "3. Click TUNNEL SETUP in W-PPR and save the hostname and tunnel token.\n\n"
                "Quick Tunnels are no longer used by this version."
            )

        tunnel_config = self._read_named_tunnel_config()
        hostname = settings["hostname"]
        port = settings["local_port"]
        token = str(tunnel_config.get("token") or "").strip()

        with self._lock:
            if self._room_open or self._opening:
                raise RuntimeError("Web Comms is already open or is still opening.")
            self._opening = True
            self._endpoint_event.clear()
            self._endpoint = "https://" + hostname
            self._password = secrets.token_urlsafe(12)
            password = self._password
            self._cloudflared_output.clear()
            self._active_tunnel_token = token

        try:
            executable = _find_cloudflared_executable()
            if not executable:
                raise RuntimeError(
                    "cloudflared was not found. W-PPR checked PATH and common Windows installation folders, "
                    "including C:\\Program Files (x86)\\cloudflared\\cloudflared.exe.\n\n"
                    "Install Cloudflare Tunnel (cloudflared), then press OPEN COMMS again."
                )

            try:
                server = _LocalWebSocketServer(("127.0.0.1", port), _BridgeRequestHandler)
            except OSError as exc:
                raise RuntimeError(
                    "W-PPR could not bind its local WebSocket bridge to 127.0.0.1:"
                    + str(port) + ".\n\n"
                    "That port may already be in use. Close any other W-PPR bridge instance "
                    "and try again.\n\nDetails: " + str(exc)
                ) from exc
            server.manager = self
            with self._lock:
                self._server = server
                self._server_thread = threading.Thread(
                    target=server.serve_forever,
                    kwargs={"poll_interval": 0.25},
                    daemon=True,
                    name="W-PPR-Local-WebSocket-Server"
                )
                self._server_thread.start()

            creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0) if os.name == "nt" else 0
            process = subprocess.Popen(
                [executable, "tunnel", "--no-autoupdate", "run", "--token", token],
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
                bufsize=1,
                creationflags=creationflags
            )
            with self._lock:
                self._tunnel_process = process
                self._tunnel_thread = threading.Thread(
                    target=self._read_tunnel_output,
                    args=(process,),
                    daemon=True,
                    name="W-PPR-Named-Cloudflare-Tunnel"
                )
                self._tunnel_thread.start()

            deadline = time.monotonic() + 60.0
            while time.monotonic() < deadline:
                if self._endpoint_event.wait(0.25):
                    break
                if process.poll() is not None:
                    details = "\n".join(self._cloudflared_output)
                    raise RuntimeError(
                        "cloudflared exited before registering a connection to the named Tunnel.\n\n"
                        "Check that the token is correct and that the Cloudflare Tunnel exists.\n\n"
                        + ("Last output:\n" + details if details else "cloudflared produced no diagnostic output.")
                    )
            if not self._endpoint_event.is_set():
                details = "\n".join(self._cloudflared_output)
                raise RuntimeError(
                    "Timed out waiting for cloudflared to register a connection to the named Tunnel.\n\n"
                    "In Cloudflare, check that the tunnel is enabled and that its connector status becomes Healthy.\n\n"
                    + ("Last output:\n" + details if details else "cloudflared produced no diagnostic output.")
                )

            with self._lock:
                self._room_open = True
                self._opening = False
                endpoint = self._endpoint
            return {"endpoint": endpoint, "password": password}

        except Exception:
            with self._lock:
                self._opening = False
            self.close_room()
            raise

    def _read_tunnel_output(self, process):
        try:
            if process.stdout is None:
                return
            for raw_line in process.stdout:
                line = ANSI_RE.sub("", raw_line).strip()
                if not line:
                    continue
                token = self._active_tunnel_token
                if token:
                    line = line.replace(token, "[REDACTED TUNNEL TOKEN]")
                self._cloudflared_output.append(line[-500:])
                if "registered tunnel connection" in line.casefold():
                    self._endpoint_event.set()
        except Exception:
            pass

    def close_room(self):
        with self._lock:
            clients = list(self._clients.values())
            server = self._server
            process = self._tunnel_process
            was_open = self._room_open
            self._room_open = False
            self._opening = False
            self._password = None
            self._endpoint = None
            self._endpoint_event.clear()
            self._server = None
            self._server_thread = None
            self._tunnel_process = None
            self._tunnel_thread = None
            self._active_tunnel_token = None
            self._history.clear()

        if was_open:
            for client in clients:
                try:
                    _send_json(client, {"event": "closed", "message": "The host closed Web Comms."})
                except Exception:
                    pass

        for client in clients:
            try:
                client["sock"].shutdown(socket.SHUT_RDWR)
            except Exception:
                pass
            try:
                client["sock"].close()
            except Exception:
                pass
        with self._clients_lock:
            self._clients.clear()

        if process is not None:
            try:
                if process.poll() is None:
                    process.terminate()
                    process.wait(timeout=3)
            except Exception:
                try:
                    process.kill()
                except Exception:
                    pass
        if server is not None:
            try:
                server.shutdown()
            except Exception:
                pass
            try:
                server.server_close()
            except Exception:
                pass
        while True:
            try:
                self._incoming.get_nowait()
            except queue.Empty:
                break

    def set_recipients(self, recipients):
        cleaned, seen = [], set()
        for item in recipients or []:
            label = str(item).strip()[:48]
            key = label.casefold()
            if label and key not in seen:
                seen.add(key)
                cleaned.append(label)
        if not any(item.casefold() == "cozmo" for item in cleaned):
            cleaned.insert(0, "Cozmo")
        if not any(item.casefold() == "broadcast" for item in cleaned):
            cleaned.insert(1, "Broadcast")
        with self._lock:
            if cleaned == self._recipients:
                return
            self._recipients = cleaned
            active = self._room_open
        if active:
            self._broadcast({"event": "recipients", "recipients": cleaned})

    def publish_message(self, text):
        # Legacy broadcast shortcut disabled: all delivery belongs to PPR FIFO.
        return False

    def record_public_history(self, sender, text):
        """Record one public packet for later joins without delivering it."""
        clean = str(text or "").strip()
        if not clean:
            return
        with self._lock:
            if not self._room_open:
                return
            self._history.append({
                "event": "message",
                "id": uuid.uuid4().hex,
                "timestamp": _utc_now(),
                "sender": str(sender or "PPR"),
                "target": "Broadcast",
                "text": clean[:MAX_MESSAGE_CHARS],
                "origin": "ppr"
            })

    def send_to_guest(self, client_id, text):
        """Deliver exactly one item selected by a Web guest's PPR FIFO queue."""
        client_id = str(client_id or "").strip()
        clean = str(text or "").strip()
        if not client_id or not clean:
            return False
        with self._lock:
            if not self._room_open:
                return False
        with self._clients_lock:
            client = self._clients.get(client_id)
        if client is None:
            return False
        private = clean.startswith("[Targeted from ")
        event = {
            "event": "message",
            "id": uuid.uuid4().hex,
            "timestamp": _utc_now(),
            "sender": "PPR",
            "target": ("Private" if private else "Broadcast"),
            "text": clean[:MAX_MESSAGE_CHARS],
            "origin": "ppr"
        }
        try:
            _send_json(client, event)
            return True
        except Exception:
            self._drop_client(client_id)
            return False

    def drain_incoming(self):
        messages = []
        while True:
            try:
                messages.append(self._incoming.get_nowait())
            except queue.Empty:
                break
        return messages

    def drain_events(self):
        events = []
        while True:
            try:
                events.append(self._events.get_nowait())
            except queue.Empty:
                break
        return events

    def serve_websocket(self, sock, stream):
        client = None
        try:
            while True:
                opcode, payload = _read_ws_message(stream)
                if opcode == 8:
                    try:
                        sock.sendall(_make_frame(payload[:125], 8))
                    except OSError:
                        pass
                    break
                if opcode == 9:
                    sock.sendall(_make_frame(payload[:125], 10))
                    continue
                if opcode == 10:
                    continue
                try:
                    message = json.loads(payload.decode("utf-8"))
                except Exception:
                    if client:
                        _send_json(client, {"event": "error", "message": "Invalid JSON message."})
                    continue
                if not isinstance(message, dict):
                    continue
                if client is None:
                    client = self._join_client(sock, message)
                    if client is None:
                        break
                else:
                    self._handle_guest_message(client, message)
        except (ConnectionError, OSError, ValueError, UnicodeDecodeError):
            pass
        finally:
            if client is not None:
                self._drop_client(client["id"])
            try:
                sock.close()
            except Exception:
                pass

    def _join_client(self, sock, message):
        if message.get("type") != "join":
            return None
        name = _safe_name(message.get("name"))
        supplied = str(message.get("password") or "").strip()

        with self._lock:
            expected = self._password
            if not self._room_open:
                failure_reason = "room_closed"
            elif not expected:
                failure_reason = "room_password_unavailable"
            elif not hmac.compare_digest(supplied, expected):
                failure_reason = "password_mismatch"
            else:
                failure_reason = None

        if failure_reason:
            self._events.put({
                "kind": "join_rejected",
                "reason": failure_reason,
                "name": name,
                "timestamp": _utc_now()
            })
            temporary = {"sock": sock, "send_lock": threading.Lock()}
            try:
                _send_json(temporary, {
                    "event": "error",
                    "message": "That room password is incorrect or the host has closed the room."
                })
            except Exception:
                pass
            return None

        with self._clients_lock:
            if len(self._clients) >= MAX_GUESTS:
                self._events.put({
                    "kind": "join_rejected",
                    "reason": "room_full",
                    "name": name,
                    "timestamp": _utc_now()
                })
                temporary = {"sock": sock, "send_lock": threading.Lock()}
                try:
                    _send_json(temporary, {"event": "error", "message": "This room is full."})
                except Exception:
                    pass
                return None
            client_id = uuid.uuid4().hex
            client = {
                "id": client_id,
                "name": name,
                "sock": sock,
                "send_lock": threading.Lock(),
                "last_message": 0.0,
                "message_times": deque()
            }
            self._clients[client_id] = client
            participants = [
                {"id": item["id"], "name": item["name"]}
                for item in self._clients.values()
            ]
        with self._lock:
            history = list(self._history)[-40:]
            recipients = list(self._recipients)
        try:
            _send_json(client, {
                "event": "joined",
                "client_id": client_id,
                "name": name,
                "history": history,
                "participants": participants,
                "recipients": recipients
            })
        except Exception:
            self._drop_client(client_id)
            return None
        self._events.put({
            "kind": "guest_joined",
            "name": name,
            "client_id": client_id,
            "guest_count": len(participants),
            "timestamp": _utc_now()
        })
        self._broadcast({
            "event": "presence",
            "action": "joined",
            "participant": {"id": client_id, "name": name}
        }, exclude=client_id)
        return client

    def _handle_guest_message(self, client, message):
        if message.get("type") != "message":
            return
        text = str(message.get("text") or "").strip()
        if not text or len(text) > MAX_MESSAGE_CHARS:
            _send_json(client, {
                "event": "error",
                "message": f"Message must contain 1–{MAX_MESSAGE_CHARS} characters."
            })
            return
        now = time.monotonic()
        times = client["message_times"]
        while times and now - times[0] > 60:
            times.popleft()
        if now - client["last_message"] < MIN_MESSAGE_INTERVAL or len(times) >= MAX_MESSAGES_PER_MINUTE:
            _send_json(client, {"event": "error", "message": "Please slow down before sending another message."})
            return
        with self._lock:
            active = self._room_open
        if not active:
            _send_json(client, {"event": "closed", "message": "The host closed Web Comms."})
            return
        client["last_message"] = now
        times.append(now)
        # Raw guest content is input-only. PPR alone resolves and routes it.
        self._incoming.put({
            "sender": client["name"],
            "client_id": client["id"],
            "target": "PPR",
            "text": text,
            "timestamp": _utc_now()
        })

    def _broadcast(self, payload, exclude=None):
        with self._clients_lock:
            clients = [c for cid, c in self._clients.items() if cid != exclude]
        failed = []
        for client in clients:
            try:
                _send_json(client, payload)
            except Exception:
                failed.append(client["id"])
        for client_id in failed:
            self._drop_client(client_id)

    def _drop_client(self, client_id):
        with self._clients_lock:
            client = self._clients.pop(client_id, None)
            participants = [
                {"id": item["id"], "name": item["name"]}
                for item in self._clients.values()
            ]
        if client is None:
            return
        self._events.put({
            "kind": "guest_left",
            "name": client.get("name") or "Guest",
            "client_id": client_id,
            "timestamp": _utc_now()
        })
        try:
            client["sock"].shutdown(socket.SHUT_RDWR)
        except Exception:
            pass
        try:
            client["sock"].close()
        except Exception:
            pass
        if self.active:
            self._broadcast({
                "event": "presence",
                "action": "left",
                "participant": {"id": client_id, "name": client["name"]},
                "participants": participants
            })
