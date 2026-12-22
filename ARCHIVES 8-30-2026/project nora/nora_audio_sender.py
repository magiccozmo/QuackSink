"""
Nora Audio Sender — first PPR/Nora audio-input proof of concept.

This app does not control Nora's page or upload an attachment. It detects the
Nuance Labs page through the same local Chromium CDP endpoint used by W-PPR,
then plays a selected audio file to a chosen Windows output device. With a
virtual audio cable, that output becomes Nora's microphone input.

Designed for Windows + a Chromium-family browser exposing CDP on port 9222.
"""
from __future__ import annotations

import json
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

import numpy as np
import sounddevice as sd
import soundfile as sf


APP_TITLE = "Nora Audio Sender — PPR proof of concept"
DEFAULT_CDP_ORIGIN = "http://127.0.0.1:9222"
NORA_HOSTS = {"app.nuancelabs.ai", "nora.nuancelabs.ai"}
SCAN_INTERVAL_MS = 2500
CDP_TIMEOUT_SECONDS = 1.25


def _local_cdp_list_url(origin: str) -> str:
    """Accept only a local CDP origin or its /json/list endpoint."""
    raw = (origin or "").strip().rstrip("/")
    if not raw:
        raise ValueError("Enter the browser CDP address.")
    parsed = urllib.parse.urlparse(raw if "://" in raw else "http://" + raw)
    if parsed.scheme not in ("http", "https"):
        raise ValueError("The CDP address must use HTTP or HTTPS.")
    if parsed.hostname not in ("127.0.0.1", "localhost", "::1"):
        raise ValueError("For safety, this app only connects to a local CDP endpoint.")
    if parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise ValueError("Enter only the local CDP origin, without credentials or query text.")
    if parsed.path.rstrip("/").endswith("/json/list"):
        path = parsed.path
    elif parsed.path in ("", "/"):
        path = "/json/list"
    else:
        raise ValueError("Use the CDP origin, for example http://127.0.0.1:9222.")
    return urllib.parse.urlunparse((parsed.scheme, parsed.netloc, path, "", "", ""))


def find_nora_tabs(cdp_origin: str) -> list[dict]:
    """Discover Nuance Labs page targets without changing or activating them."""
    endpoint = _local_cdp_list_url(cdp_origin)
    request = urllib.request.Request(
        endpoint,
        headers={"Accept": "application/json", "Cache-Control": "no-cache"},
    )
    with urllib.request.urlopen(request, timeout=CDP_TIMEOUT_SECONDS) as response:
        if response.status != 200:
            raise RuntimeError(f"CDP returned HTTP {response.status}.")
        payload = json.loads(response.read().decode("utf-8", errors="replace"))

    found = []
    for target in payload if isinstance(payload, list) else []:
        if target.get("type") != "page":
            continue
        url = str(target.get("url") or "")
        title = str(target.get("title") or "(untitled tab)")
        host = (urllib.parse.urlparse(url).hostname or "").lower()
        if host not in NORA_HOSTS:
            continue
        found.append({
            "id": str(target.get("id") or ""),
            "title": title,
            "url": url,
        })
    return found


def list_playback_devices() -> list[dict]:
    """Return PortAudio devices that can accept playback."""
    result = []
    for index, device in enumerate(sd.query_devices()):
        channels = int(device.get("max_output_channels") or 0)
        if channels <= 0:
            continue
        hostapi_index = int(device.get("hostapi", 0))
        try:
            hostapi = sd.query_hostapis(hostapi_index).get("name", "Audio")
        except Exception:
            hostapi = "Audio"
        result.append({
            "index": index,
            "name": str(device.get("name") or f"Device {index}"),
            "channels": channels,
            "samplerate": float(device.get("default_samplerate") or 0),
            "hostapi": str(hostapi),
        })
    return result


class NoraAudioSender:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry("850x570")
        self.root.minsize(760, 520)

        self.cdp_origin_var = tk.StringVar(value=DEFAULT_CDP_ORIGIN)
        self.tab_var = tk.StringVar()
        self.device_var = tk.StringVar()
        self.browser_status_var = tk.StringVar(value="Checking for the Nora tab…")
        self.audio_status_var = tk.StringVar(value="Checking playback devices…")
        self.activity_var = tk.StringVar(value="Idle.")
        self._targets: dict[str, dict] = {}
        self._devices: dict[str, dict] = {}
        self._scan_in_progress = False
        self._sending = False
        self._stop_requested = threading.Event()

        self._build_ui()
        self.refresh_devices()
        self.refresh_tabs()
        self.root.after(SCAN_INTERVAL_MS, self._schedule_scan)
        self.root.protocol("WM_DELETE_WINDOW", self.close)

    def _build_ui(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        outer = ttk.Frame(self.root, padding=18)
        outer.pack(fill="both", expand=True)

        ttk.Label(
            outer, text="Nora Audio Sender",
            font=("Segoe UI", 19, "bold")
        ).pack(anchor="w")
        ttk.Label(
            outer,
            text="First experiment: send a prerecorded audio file through Nora's normal microphone path.",
            wraplength=790,
        ).pack(anchor="w", pady=(3, 15))

        browser_box = ttk.LabelFrame(outer, text="1. Browser / Nora tab", padding=12)
        browser_box.pack(fill="x", pady=(0, 12))

        endpoint_row = ttk.Frame(browser_box)
        endpoint_row.pack(fill="x")
        ttk.Label(endpoint_row, text="PPR CDP address:").pack(side="left")
        ttk.Entry(endpoint_row, textvariable=self.cdp_origin_var, width=34).pack(
            side="left", padx=(8, 8)
        )
        ttk.Button(endpoint_row, text="SCAN NOW", command=self.refresh_tabs).pack(side="left")

        ttk.Label(browser_box, textvariable=self.browser_status_var, wraplength=780).pack(
            anchor="w", pady=(10, 5)
        )
        tab_row = ttk.Frame(browser_box)
        tab_row.pack(fill="x")
        ttk.Label(tab_row, text="Detected tab:").pack(side="left")
        self.tab_combo = ttk.Combobox(
            tab_row, textvariable=self.tab_var, state="readonly", width=86
        )
        self.tab_combo.pack(side="left", fill="x", expand=True, padx=(8, 0))

        audio_box = ttk.LabelFrame(outer, text="2. Audio route", padding=12)
        audio_box.pack(fill="x", pady=(0, 12))
        ttk.Label(
            audio_box,
            text=(
                "For VB-Audio Cable: choose “CABLE Input” below, and set Nora's browser "
                "microphone to “CABLE Output”. Set this before starting Nora's call."
            ),
            wraplength=780,
        ).pack(anchor="w")
        device_row = ttk.Frame(audio_box)
        device_row.pack(fill="x", pady=(9, 4))
        ttk.Label(device_row, text="Playback device:").pack(side="left")
        self.device_combo = ttk.Combobox(
            device_row, textvariable=self.device_var, state="readonly", width=72
        )
        self.device_combo.pack(side="left", fill="x", expand=True, padx=(8, 8))
        ttk.Button(device_row, text="REFRESH DEVICES", command=self.refresh_devices).pack(side="left")
        ttk.Label(audio_box, textvariable=self.audio_status_var, wraplength=780).pack(
            anchor="w", pady=(5, 0)
        )

        action_row = ttk.Frame(outer)
        action_row.pack(fill="x", pady=(5, 12))
        self.send_button = ttk.Button(
            action_row, text="SEND", command=self.choose_and_send, state="disabled"
        )
        self.send_button.pack(side="left")
        self.stop_button = ttk.Button(
            action_row, text="STOP AUDIO", command=self.stop_playback, state="disabled"
        )
        self.stop_button.pack(side="left", padx=(8, 0))
        ttk.Label(action_row, textvariable=self.activity_var).pack(side="left", padx=(15, 0))

        notes = ttk.LabelFrame(outer, text="Important for this first test", padding=12)
        notes.pack(fill="both", expand=True)
        note_text = (
            "• The Nora conversation must already be running. This app does not start a call.\n"
            "• Make sure Nora is selected in the Nuance Labs page. The app detects the Nuance "
            "Labs tab; it cannot yet verify which persona is selected inside the page.\n"
            "• The browser microphone must be the virtual cable's recording endpoint "
            "(for VB-CABLE: CABLE Output). This app plays to its matching playback endpoint "
            "(CABLE Input).\n"
            "• This is device-level audio routing, not tab-isolated injection. Any other app "
            "using the same virtual microphone may receive the audio too.\n"
            "• The app does not click the page, upload an attachment, capture Nora's reply, "
            "or connect to the PPR message router yet."
        )
        ttk.Label(notes, text=note_text, justify="left", wraplength=780).pack(anchor="w")

        ttk.Label(
            outer,
            text="PPR browser discovery: local Chromium CDP • default port 9222",
            foreground="#666666",
        ).pack(anchor="w", pady=(10, 0))

        self.tab_combo.bind("<<ComboboxSelected>>", lambda _event: self._update_send_state())
        self.device_combo.bind("<<ComboboxSelected>>", lambda _event: self._update_send_state())

    def _schedule_scan(self):
        self.refresh_tabs()
        self.root.after(SCAN_INTERVAL_MS, self._schedule_scan)

    def refresh_tabs(self):
        if self._scan_in_progress:
            return
        self._scan_in_progress = True
        endpoint = self.cdp_origin_var.get().strip()
        threading.Thread(
            target=self._scan_worker, args=(endpoint,), daemon=True, name="Nora-CDP-Scan"
        ).start()

    def _scan_worker(self, endpoint: str):
        try:
            tabs = find_nora_tabs(endpoint)
            error = None
        except Exception as exc:
            tabs = []
            error = str(exc)
        try:
            self.root.after(0, self._apply_scan, tabs, error)
        except tk.TclError:
            pass

    def _apply_scan(self, tabs: list[dict], error: str | None):
        self._scan_in_progress = False
        previous = self.tab_var.get()
        self._targets.clear()

        labels = []
        for tab in tabs:
            tab_id = tab.get("id") or f"target-{len(labels) + 1}"
            label = f"{tab.get('title')}  |  {tab.get('url')}"
            if label in self._targets:
                label += f"  |  {tab_id[:8]}"
            self._targets[label] = tab
            labels.append(label)

        self.tab_combo["values"] = labels
        if previous in self._targets:
            self.tab_var.set(previous)
        elif labels:
            self.tab_var.set(labels[0])
        else:
            self.tab_var.set("")

        if error:
            self.browser_status_var.set(
                "Browser not found at the CDP address. Start the PPR-controlled browser "
                "with its remote-debugging endpoint on port 9222. Details: " + error
            )
        elif not labels:
            self.browser_status_var.set(
                "No Nuance Labs Nora page found. Open Nora in the browser controlled by PPR, "
                "then scan again."
            )
        else:
            count_text = "1 Nuance Labs tab found." if len(labels) == 1 else f"{len(labels)} Nuance Labs tabs found."
            self.browser_status_var.set(
                count_text + " Confirm that Nora (not Emma) is selected in the page."
            )
        self._update_send_state()

    def refresh_devices(self):
        previous = self.device_var.get()
        try:
            devices = list_playback_devices()
            error = None
        except Exception as exc:
            devices = []
            error = str(exc)

        self._devices.clear()
        labels = []
        preferred = None
        for device in devices:
            label = (
                f"{device['index']} — {device['name']} "
                f"({device['channels']} output channels; {device['hostapi']})"
            )
            self._devices[label] = device
            labels.append(label)
            folded = device["name"].casefold()
            if preferred is None and (
                "cable input" in folded or "voicemeeter input" in folded
            ):
                preferred = label

        self.device_combo["values"] = labels
        if previous in self._devices:
            self.device_var.set(previous)
        elif preferred:
            self.device_var.set(preferred)
        else:
            self.device_var.set("")

        if error:
            self.audio_status_var.set("Could not enumerate audio devices: " + error)
        elif preferred:
            self.audio_status_var.set(
                "Virtual-cable playback endpoint detected and selected. Confirm the matching "
                "recording endpoint is selected as Nora's microphone."
            )
        elif labels:
            self.audio_status_var.set(
                "No standard VB-CABLE playback endpoint was recognized. Choose the playback "
                "side of your virtual audio cable; ordinary speakers will not feed Nora's mic."
            )
        else:
            self.audio_status_var.set(
                "No playback devices found. Check Windows audio devices and refresh."
            )
        self._update_send_state()

    def _update_send_state(self):
        ready = bool(self._targets) and self.tab_var.get() in self._targets
        ready = ready and self.device_var.get() in self._devices
        ready = ready and not self._sending
        self.send_button.configure(state="normal" if ready else "disabled")
        self.stop_button.configure(state="normal" if self._sending else "disabled")

    def choose_and_send(self):
        if self._sending:
            return
        target = self._targets.get(self.tab_var.get())
        device = self._devices.get(self.device_var.get())
        if not target or not device:
            messagebox.showwarning(APP_TITLE, "A Nora tab and playback device must be selected.")
            self.refresh_tabs()
            return

        file_path = filedialog.askopenfilename(
            title="Choose audio to send to Nora",
            filetypes=[
                ("Audio files", "*.wav *.flac *.ogg *.aiff *.aif *.mp3"),
                ("All files", "*.*"),
            ],
        )
        if not file_path:
            return

        device_name = device["name"]
        warning = (
            f"Audio file: {Path(file_path).name}\n"
            f"Playback device: {device_name}\n\n"
            "Before sending, confirm:\n"
            "• Nora is selected and her live conversation is running.\n"
            "• Nora's browser microphone is set to the virtual cable's recording side "
            "(VB-CABLE: CABLE Output).\n"
            "• The selected playback device is the matching cable input "
            "(VB-CABLE: CABLE Input).\n\n"
            "Send this audio now?"
        )
        if not messagebox.askyesno(APP_TITLE, warning):
            return

        try:
            data, samplerate = sf.read(file_path, dtype="float32", always_2d=True)
            if data.size == 0 or data.shape[0] == 0:
                raise ValueError("The selected audio file contains no samples.")
            data = self._fit_channels(data, device["channels"])
            sd.check_output_settings(
                device=device["index"],
                samplerate=int(samplerate),
                channels=int(data.shape[1]),
                dtype="float32",
            )
        except Exception as exc:
            messagebox.showerror(
                APP_TITLE,
                "The file could not be prepared for this playback device.\n\n"
                + str(exc)
                + "\n\nFor the first test, try a PCM WAV file at 44.1 kHz or 48 kHz.",
            )
            return

        self._sending = True
        self._stop_requested.clear()
        self.activity_var.set(f"Sending {Path(file_path).name}…")
        self._update_send_state()
        threading.Thread(
            target=self._play_worker,
            args=(data, int(samplerate), device["index"], Path(file_path).name),
            daemon=True,
            name="Nora-Audio-Playback",
        ).start()

    @staticmethod
    def _fit_channels(data: np.ndarray, max_channels: int) -> np.ndarray:
        """Convert to mono or stereo to fit the selected output endpoint."""
        if max_channels < 1:
            raise ValueError("The selected device has no playback channels.")
        if max_channels == 1:
            if data.shape[1] == 1:
                return data
            return np.mean(data, axis=1, keepdims=True, dtype=np.float32)
        if data.shape[1] == 1:
            return np.repeat(data, 2, axis=1)
        if data.shape[1] == 2:
            return data
        return np.mean(data, axis=1, keepdims=True, dtype=np.float32).repeat(2, axis=1)

    def _play_worker(self, data, samplerate: int, device_index: int, filename: str):
        error = None
        try:
            sd.play(
                data,
                samplerate=samplerate,
                device=device_index,
                blocking=True,
            )
        except Exception as exc:
            if not self._stop_requested.is_set():
                error = str(exc)
        try:
            self.root.after(0, self._play_finished, filename, error)
        except tk.TclError:
            pass

    def _play_finished(self, filename: str, error: str | None):
        was_stopped = self._stop_requested.is_set()
        self._sending = False
        self._stop_requested.clear()
        if error:
            self.activity_var.set("Playback failed.")
            messagebox.showerror(APP_TITLE, "Audio playback failed:\n\n" + error)
        elif was_stopped:
            self.activity_var.set("Playback stopped.")
        else:
            self.activity_var.set(f"Finished sending {filename}.")
        self._update_send_state()

    def stop_playback(self):
        if not self._sending:
            return
        self._stop_requested.set()
        try:
            sd.stop()
        except Exception:
            pass
        self.activity_var.set("Stopping audio…")
        self.stop_button.configure(state="disabled")

    def close(self):
        if self._sending:
            self._stop_requested.set()
            try:
                sd.stop()
            except Exception:
                pass
        self.root.destroy()


def main():
    root = tk.Tk()
    NoraAudioSender(root)
    root.mainloop()


if __name__ == "__main__":
    main()
