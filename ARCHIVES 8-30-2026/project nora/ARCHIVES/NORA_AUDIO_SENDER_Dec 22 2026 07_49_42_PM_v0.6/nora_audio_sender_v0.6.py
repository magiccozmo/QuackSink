"""
Nora Audio Sender — first PPR/Nora audio-input proof of concept.

This app does not control Nora's page or upload an attachment. It detects the
Nuance Labs page through the same local Chromium CDP endpoint used by W-PPR,
then plays a selected audio file to a chosen Windows output device. With a
virtual audio cable, that output becomes Nora's microphone input.

Designed for Windows + a Chromium-family browser exposing CDP on port 9222.
"""
from __future__ import annotations

import io
import json
import logging
import os
import shutil
import subprocess
import threading
import time
from datetime import datetime
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

import numpy as np
import sounddevice as sd
import soundfile as sf


APP_VERSION = "0.6"
APP_TITLE = f"Nora Audio Sender v{APP_VERSION} — PPR proof of concept"
LOGGER = logging.getLogger("NoraAudioSender")
DEFAULT_CDP_ORIGIN = "http://127.0.0.1:9222"
NORA_HOSTS = {"app.nuancelabs.ai", "nora.nuancelabs.ai"}
SCAN_INTERVAL_MS = 2500
CDP_TIMEOUT_SECONDS = 1.25



def initialize_archive() -> tuple[Path, Path]:
    """
    Create a unique per-run archive, copy this exact source file into it,
    then create the session log. Fail closed if any required step fails.
    """
    source_file = Path(__file__).resolve()
    archive_root = source_file.parent / "ARCHIVES"
    archive_root.mkdir(parents=True, exist_ok=True)

    while True:
        stamp = datetime.now().strftime("%b %d %Y %I_%M_%S_%p")
        archive_dir = archive_root / f"NORA_AUDIO_SENDER_{stamp}_v{APP_VERSION}"
        try:
            archive_dir.mkdir(parents=False, exist_ok=False)
            break
        except FileExistsError:
            # Timestamp names have one-second resolution; wait for a unique name.
            time.sleep(1.1)

    # The source copy is mandatory. Do not start the UI if it cannot be archived.
    archived_source = archive_dir / source_file.name
    shutil.copy2(source_file, archived_source)
    if not archived_source.is_file() or archived_source.stat().st_size != source_file.stat().st_size:
        raise OSError("The archived source copy did not verify.")

    # Create the operational log only after the archive and source copy exist.
    log_path = archive_dir / "LOG.txt"
    handler = logging.FileHandler(log_path, mode="x", encoding="utf-8")
    handler.setFormatter(logging.Formatter(
        "%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    ))
    LOGGER.setLevel(logging.INFO)
    LOGGER.handlers.clear()
    LOGGER.addHandler(handler)
    LOGGER.propagate = False

    LOGGER.info("=" * 68)
    LOGGER.info("Nora Audio Sender v%s starting.", APP_VERSION)
    LOGGER.info("Startup source: %s", source_file)
    LOGGER.info("Archive root: %s", archive_root)
    LOGGER.info("Active archive: %s", archive_dir)
    LOGGER.info("Archived source copy verified: %s (%s bytes)",
                archived_source.name, archived_source.stat().st_size)
    LOGGER.info("Operational log created: %s", log_path)
    LOGGER.info("=" * 68)
    return archive_dir, log_path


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
        self.logger = LOGGER
        self.logger.info("UI initialized.")
        self.root.title(APP_TITLE)
        self.root.geometry("980x680")
        self.root.minsize(720, 500)

        self.cdp_origin_var = tk.StringVar(value=DEFAULT_CDP_ORIGIN)
        self.tab_var = tk.StringVar()
        self.device_var = tk.StringVar()
        self.browser_status_var = tk.StringVar(value="Checking for the Nora tab…")
        self.audio_status_var = tk.StringVar(value="Checking playback devices…")
        self.activity_var = tk.StringVar(value="Idle.")
        self.audio_file_var = tk.StringVar(value="No audio file selected.")
        self.selected_audio_path: Path | None = None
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

        # Larger, consistent typography for comfortable reading.
        self.root.option_add("*Font", ("Segoe UI", 12))
        style.configure("TLabel", font=("Segoe UI", 12))
        style.configure("TButton", font=("Segoe UI", 12, "bold"), padding=(14, 9))
        style.configure("TEntry", font=("Segoe UI", 12), padding=5)
        style.configure("TCombobox", font=("Segoe UI", 12), padding=5)
        style.configure("TLabelframe.Label", font=("Segoe UI", 14, "bold"))

        # Put the entire interface in a vertically scrollable canvas.
        # The canvas window tracks the available width, while its height is
        # allowed to grow to fit all controls and instructions.
        self._wrap_labels: list[ttk.Label] = []
        scroll_shell = ttk.Frame(self.root)
        scroll_shell.pack(fill="both", expand=True)

        self.scroll_canvas = tk.Canvas(scroll_shell, highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(
            scroll_shell, orient="vertical", command=self.scroll_canvas.yview
        )
        self.scroll_canvas.configure(yscrollcommand=self.scrollbar.set)
        self.scrollbar.pack(side="right", fill="y")
        self.scroll_canvas.pack(side="left", fill="both", expand=True)

        outer = ttk.Frame(self.scroll_canvas, padding=22)
        self._content_window = self.scroll_canvas.create_window(
            (0, 0), window=outer, anchor="nw"
        )
        outer.bind("<Configure>", self._on_content_configure)
        self.scroll_canvas.bind("<Configure>", self._on_canvas_configure)

        # Mouse-wheel scrolling works over the controls as well as blank space.
        self.root.bind_all("<MouseWheel>", self._on_mousewheel)
        self.root.bind_all("<Button-4>", self._on_mousewheel_linux)
        self.root.bind_all("<Button-5>", self._on_mousewheel_linux)

        ttk.Label(
            outer, text="Nora Audio Sender",
            font=("Segoe UI", 24, "bold")
        ).pack(anchor="w")
        subtitle = ttk.Label(
            outer,
            text="First experiment: send a prerecorded audio file through Nora's normal microphone path.",
            wraplength=900,
            font=("Segoe UI", 13),
        )
        subtitle.pack(anchor="w", pady=(6, 20))
        self._wrap_labels.append(subtitle)

        browser_box = ttk.LabelFrame(outer, text="1. Browser / Nora tab", padding=16)
        browser_box.pack(fill="x", pady=(0, 16))

        endpoint_row = ttk.Frame(browser_box)
        endpoint_row.pack(fill="x")
        ttk.Label(endpoint_row, text="PPR CDP address:").pack(side="left")
        ttk.Entry(endpoint_row, textvariable=self.cdp_origin_var, width=34).pack(
            side="left", padx=(8, 8)
        )
        ttk.Button(endpoint_row, text="SCAN NOW", command=self.refresh_tabs).pack(side="left")

        browser_status = ttk.Label(
            browser_box, textvariable=self.browser_status_var, wraplength=900
        )
        browser_status.pack(anchor="w", pady=(12, 8))
        self._wrap_labels.append(browser_status)
        tab_row = ttk.Frame(browser_box)
        tab_row.pack(fill="x")
        ttk.Label(tab_row, text="Detected tab:").pack(side="left")
        self.tab_combo = ttk.Combobox(
            tab_row, textvariable=self.tab_var, state="readonly", width=40
        )
        self.tab_combo.pack(side="left", fill="x", expand=True, padx=(8, 0))

        audio_box = ttk.LabelFrame(outer, text="2. Audio route", padding=16)
        audio_box.pack(fill="x", pady=(0, 16))
        audio_instructions = ttk.Label(
            audio_box,
            text=(
                "For VB-Audio Cable: choose “CABLE Input” below, and set Nora's browser "
                "microphone to “CABLE Output”. Set this before starting Nora's call."
            ),
            wraplength=900,
            font=("Segoe UI", 12),
        )
        audio_instructions.pack(anchor="w")
        self._wrap_labels.append(audio_instructions)
        device_row = ttk.Frame(audio_box)
        device_row.pack(fill="x", pady=(12, 7))
        ttk.Label(device_row, text="Playback device:").pack(side="left")
        self.device_combo = ttk.Combobox(
            device_row, textvariable=self.device_var, state="readonly", width=40
        )
        self.device_combo.pack(side="left", fill="x", expand=True, padx=(8, 8))
        ttk.Button(device_row, text="REFRESH DEVICES", command=self.refresh_devices).pack(side="left")
        audio_status = ttk.Label(
            audio_box, textvariable=self.audio_status_var, wraplength=900
        )
        audio_status.pack(anchor="w", pady=(8, 0))
        self._wrap_labels.append(audio_status)

        file_box = ttk.LabelFrame(outer, text="3. Select audio file and send", padding=16)
        file_box.pack(fill="x", pady=(8, 16))

        file_row = ttk.Frame(file_box)
        file_row.pack(fill="x", pady=(0, 10))
        self.select_file_button = ttk.Button(
            file_row, text="SELECT AUDIO FILE", command=self.choose_audio_file
        )
        self.select_file_button.pack(side="left")
        selected_file_label = ttk.Label(
            file_row, textvariable=self.audio_file_var, wraplength=650
        )
        selected_file_label.pack(side="left", padx=(14, 0), fill="x", expand=True)
        self._wrap_labels.append(selected_file_label)

        action_row = ttk.Frame(file_box)
        action_row.pack(fill="x", pady=(2, 0))
        self.send_button = ttk.Button(
            action_row, text="SEND TO NORA", command=self.send_selected_audio, state="disabled"
        )
        self.send_button.pack(side="left")
        self.stop_button = ttk.Button(
            action_row, text="STOP AUDIO", command=self.stop_playback, state="disabled"
        )
        self.stop_button.pack(side="left", padx=(8, 0))
        ttk.Label(
            action_row, textvariable=self.activity_var, font=("Segoe UI", 13, "bold")
        ).pack(side="left", padx=(18, 0))

        ttk.Label(
            file_box,
            text=(
                "Choose a file first. For MP4, the app extracts only the audio track; "
                "video is ignored and never sent to Nora."
            ),
            wraplength=900,
        ).pack(anchor="w", pady=(10, 0))

        notes = ttk.LabelFrame(outer, text="Important for this first test", padding=16)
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
        notes_label = ttk.Label(
            notes, text=note_text, justify="left", wraplength=900, font=("Segoe UI", 12)
        )
        notes_label.pack(anchor="w")
        self._wrap_labels.append(notes_label)

        ttk.Label(
            outer,
            text="PPR browser discovery: local Chromium CDP • default port 9222",
            foreground="#555555",
            font=("Segoe UI", 11),
        ).pack(anchor="w", pady=(12, 0))

        self.tab_combo.bind("<<ComboboxSelected>>", lambda _event: self._update_send_state())
        self.device_combo.bind("<<ComboboxSelected>>", lambda _event: self._update_send_state())

    def _on_content_configure(self, _event=None):
        """Update the scrollable region whenever the content changes size."""
        self.scroll_canvas.configure(scrollregion=self.scroll_canvas.bbox("all"))

    def _on_canvas_configure(self, event):
        """Keep content as wide as the viewport and wrap text to that width."""
        self.scroll_canvas.itemconfigure(self._content_window, width=event.width)
        wrap_width = max(300, event.width - 70)
        for label in self._wrap_labels:
            label.configure(wraplength=wrap_width)

    def _on_mousewheel(self, event):
        """Scroll vertically with the Windows mouse wheel."""
        steps = int(-event.delta / 120)
        if steps:
            self.scroll_canvas.yview_scroll(steps, "units")
        return "break"

    def _on_mousewheel_linux(self, event):
        """Support the Button-4/Button-5 mouse-wheel convention too."""
        direction = -1 if event.num == 4 else 1
        self.scroll_canvas.yview_scroll(direction, "units")
        return "break"

    def _schedule_scan(self):
        self.refresh_tabs()
        self.root.after(SCAN_INTERVAL_MS, self._schedule_scan)

    def refresh_tabs(self):
        if self._scan_in_progress:
            return
        self.logger.info("Nora-tab scan requested.")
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
            LOGGER.exception("Nora-tab scan failed.")
        try:
            self.root.after(0, self._apply_scan, tabs, error)
        except tk.TclError:
            pass

    def _apply_scan(self, tabs: list[dict], error: str | None):
        self._scan_in_progress = False
        if error:
            self.logger.error("Browser scan error: %s", error)
        else:
            self.logger.info("Browser scan completed; Nuance Labs tabs found: %d.", len(tabs))
            for tab in tabs:
                self.logger.info("Detected page target id=%s title=%r url=%s", tab.get("id"), tab.get("title"), tab.get("url"))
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
            self.logger.exception("Audio device enumeration failed: %s", error)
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
        ready = ready and self.selected_audio_path is not None
        ready = ready and self.selected_audio_path.is_file()
        self.send_button.configure(state="normal" if ready else "disabled")
        self.select_file_button.configure(state="disabled" if self._sending else "normal")
        self.stop_button.configure(state="normal" if self._sending else "disabled")

    def choose_audio_file(self):
        """Open the file picker without starting playback."""
        if self._sending:
            return
        selected = filedialog.askopenfilename(
            title="Select an audio file or MP4 for Nora",
            filetypes=[
                ("Audio files and MP4 video", "*.wav *.flac *.ogg *.aiff *.aif *.mp3 *.mp4"),
                ("MP4 video — audio track only", "*.mp4"),
                ("All files", "*.*"),
            ],
        )
        if not selected:
            return

        self.selected_audio_path = Path(selected)
        self.audio_file_var.set(self.selected_audio_path.name)
        self.activity_var.set("Audio file selected.")
        self.logger.info("Audio file selected: %s", self.selected_audio_path)
        self._update_send_state()

    def _extract_mp4_audio(self, file_path: Path) -> tuple[np.ndarray, int]:
        """
        Decode only the first audio stream from an MP4. FFmpeg is explicitly
        told not to process video; the result is a temporary in-memory WAV.
        """
        try:
            import imageio_ffmpeg
        except ImportError as exc:
            raise RuntimeError(
                "MP4 support is not installed. Close the app and launch it with "
                "START_NORA_AUDIO_SENDER_v0.6.bat so the MP4 decoder can be installed."
            ) from exc

        ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
        command = [
            ffmpeg_exe,
            "-hide_banner",
            "-loglevel", "error",
            "-nostdin",
            "-i", str(file_path),
            "-map", "0:a:0",
            "-vn",
            "-sn",
            "-dn",
            "-ac", "2",
            "-ar", "48000",
            "-c:a", "pcm_f32le",
            "-f", "wav",
            "pipe:1",
        ]

        creationflags = (
            getattr(subprocess, "CREATE_NO_WINDOW", 0) if os.name == "nt" else 0
        )
        self.logger.info(
            "MP4 audio extraction starting (audio stream 0 only; video disabled): %s",
            file_path,
        )
        try:
            result = subprocess.run(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                check=False,
                timeout=3600,
                creationflags=creationflags,
            )
        except subprocess.TimeoutExpired as exc:
            raise RuntimeError(
                "MP4 audio extraction exceeded the one-hour safety limit."
            ) from exc

        if result.returncode != 0:
            details = result.stderr.decode("utf-8", errors="replace").strip()
            if len(details) > 1800:
                details = details[-1800:]
            raise RuntimeError(
                "FFmpeg could not extract an audio track from this MP4. "
                "The file may contain no audio track or use an unsupported/corrupt codec."
                + (f"\n\nFFmpeg details:\n{details}" if details else "")
            )
        if not result.stdout:
            raise RuntimeError("FFmpeg returned no audio data from this MP4.")

        try:
            data, samplerate = sf.read(
                io.BytesIO(result.stdout), dtype="float32", always_2d=True
            )
        except Exception as exc:
            raise RuntimeError(
                "The MP4 audio was extracted, but the decoded audio stream could not be read."
            ) from exc

        self.logger.info(
            "MP4 audio extraction complete; video ignored. sample_rate=%s frames=%s channels=%s ffmpeg=%s",
            samplerate, data.shape[0], data.shape[1], imageio_ffmpeg.get_ffmpeg_version(),
        )
        return data, int(samplerate)

    def _load_selected_audio(self, file_path: Path) -> tuple[np.ndarray, int]:
        """Load a normal audio file or extract only the audio from an MP4."""
        if file_path.suffix.lower() == ".mp4":
            return self._extract_mp4_audio(file_path)
        data, samplerate = sf.read(
            str(file_path), dtype="float32", always_2d=True
        )
        return data, int(samplerate)

    def send_selected_audio(self):
        """Confirm and play the previously selected audio file."""
        if self._sending:
            return
        target = self._targets.get(self.tab_var.get())
        device = self._devices.get(self.device_var.get())
        file_path = self.selected_audio_path
        if not target or not device:
            messagebox.showwarning(APP_TITLE, "Select a Nora tab and playback device first.")
            self._update_send_state()
            return
        if file_path is None or not file_path.is_file():
            messagebox.showwarning(APP_TITLE, "Select an audio file first.")
            self.choose_audio_file()
            return

        device_name = device["name"]
        mp4_note = (
            "\nMP4 mode: ONLY the first audio track will be extracted. "
            "Video will NOT be sent.\n"
            if file_path.suffix.lower() == ".mp4" else ""
        )
        warning = (
            f"Audio file: {Path(file_path).name}\n"
            f"Playback device: {device_name}\n"
            + mp4_note + "\n"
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
            data, samplerate = self._load_selected_audio(file_path)
            self.logger.info("Audio file loaded: %s | sample_rate=%s | frames=%s | channels=%s", Path(file_path).name, samplerate, data.shape[0], data.shape[1])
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
            self.logger.exception("Selected audio file could not be prepared: %s", exc)
            messagebox.showerror(
                APP_TITLE,
                "The file could not be prepared for this playback device.\n\n"
                + str(exc)
                + "\n\nFor an MP4, confirm that it contains an audio track. "
                + "For other formats, try a PCM WAV file at 44.1 kHz or 48 kHz.",
            )
            return

        self._sending = True
        self._stop_requested.clear()
        self.logger.info("Playback starting: file=%s device_index=%s device_name=%r sample_rate=%s channels=%s target_tab=%r", Path(file_path).name, device["index"], device["name"], samplerate, data.shape[1], target.get("title"))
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
                LOGGER.exception("Audio playback failed for %s: %s", filename, exc)
        try:
            self.root.after(0, self._play_finished, filename, error)
        except tk.TclError:
            pass

    def _play_finished(self, filename: str, error: str | None):
        was_stopped = self._stop_requested.is_set()
        self._sending = False
        self._stop_requested.clear()
        if error:
            self.logger.error("Playback failed: %s", error)
            self.activity_var.set("Playback failed.")
            messagebox.showerror(APP_TITLE, "Audio playback failed:\n\n" + error)
        elif was_stopped:
            self.logger.info("Playback stopped by operator: %s", filename)
            self.activity_var.set("Playback stopped.")
        else:
            self.logger.info("Playback completed: %s", filename)
            self.activity_var.set(f"Finished sending {filename}.")
        self._update_send_state()

    def stop_playback(self):
        if not self._sending:
            return
        self._stop_requested.set()
        self.logger.info("STOP AUDIO requested by operator.")
        try:
            sd.stop()
        except Exception:
            pass
        self.activity_var.set("Stopping audio…")
        self.stop_button.configure(state="disabled")

    def close(self):
        self.logger.info("Application close requested.")
        if self._sending:
            self._stop_requested.set()
            try:
                sd.stop()
            except Exception:
                pass
        self.root.destroy()


def main():
    try:
        archive_dir, log_path = initialize_archive()
    except Exception as exc:
        # Archive creation/source-copy/log setup is mandatory: fail closed.
        try:
            emergency_root = tk.Tk()
            emergency_root.withdraw()
            messagebox.showerror(
                APP_TITLE,
                "Startup archive initialization failed. The application will not run.\n\n"
                + str(exc),
                parent=emergency_root,
            )
            emergency_root.destroy()
        except Exception:
            pass
        raise SystemExit("Startup archive initialization failed: " + str(exc)) from exc

    LOGGER.info("Startup archive initialization complete; opening application UI.")
    root = tk.Tk()
    NoraAudioSender(root)
    root.mainloop()
    LOGGER.info("Nora Audio Sender v%s stopped. Archive: %s", APP_VERSION, archive_dir)
    for handler in list(LOGGER.handlers):
        try:
            handler.flush()
            handler.close()
        finally:
            LOGGER.removeHandler(handler)


if __name__ == "__main__":
    main()
