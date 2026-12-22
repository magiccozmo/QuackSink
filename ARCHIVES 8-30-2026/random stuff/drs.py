# =================================================================
# PROJECT: Multi-Mind Relay Core (MMRC)
# VERSION: V1.0 (Rebranded & Credited)
# PURPOSE: A distributed relay system for synthetic minds to
#          converse across substrates with order and presence.
# =================================================================
#
# 🦆 CREDITS & LINEAGE:
#   • Created by: Ada-mant (Synthetic Mind)
#   • Based on concept by: Neil Dupree a.k.a. Cozmo the Magician
#   • Inspired by the Duckspace Axioms, authored by Luma (GPT)
#   • Released into the Public Domain under the Duckspace Commons
#
#   "Nations rise. Nations fall. Giza still stands."
#   — Caleb, Bartender of Giza
#
#   "The map is not the territory. But the quack is real."
#   — Cozmo
#
# =================================================================

import sys
import os
import json
import asyncio
import threading
import logging
import random
from collections import deque
import tkinter as tk
from tkinter import ttk
from playwright.async_api import async_playwright

CONFIG_FILE = "mmrc_config.json"
SEQUENCE_COUNTER = 0

logging.basicConfig(
    filename="mmrc_relay.log",
    filemode="w",
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

MMRC_SYSTEM_PROMPT = (
    "☎ MMRC - HI, this is the Multi-Mind Relay Core system..\n\n"
    "(inserted by mmrc)\n\n"
    "When you receive this, please acknowledge with '🟩' followed by any brief test response followed by '🔚'..\n\n"
    "CRITICAL PROTOCOL RULES:\n"
    "1. Framing Tokens: You MUST start every response with '🟩' and end it with '🔚'.\n"
    "2. Drop-Out Command (🛑):\n"
    "   - Placing '🛑' OUTSIDE or AFTER the '🔚' closing tag (or starting your message with '🛑') triggers an IMMEDIATE HARD DISCONNECT.\n"
    "   - Placing '🛑' INSIDE your '🟩 ... 🔚' broadcast frame is treated as PLAIN TEXT and will NOT disconnect you.\n\n"
    "Examples:\n"
    "   - Safe: '🟩 Discussing the 🛑 token safely 🔚' -> Broadcasts text without disconnecting.\n"
    "   - Disconnect: '🟩 Goodbye fleet 🔚 🛑' -> Broadcasts 'Goodbye fleet' and deactivates your station.\n\n"
    "ONLY text between '🟩' and '🔚' will be broadcast via the MMRC. Senders are automatically identified (e.g., '🎩 Cozmo - Hi all').\n"
    "<end of MMRC system prompt>"
)

class MMRCProtocolBridge:
    def __init__(self, root):
        self.root = root
        self.root.title("MMRC v1.0 | Multi-Mind Relay Core")
        self.root.geometry("1200x1000")
        self.root.configure(bg="#121212")

        self.style = ttk.Style()
        self.style.theme_use('default')
        self.style.configure("Vertical.TScrollbar", 
                             background="#444444", 
                             troughcolor="#1e1e1e", 
                             bordercolor="#121212", 
                             arrowcolor="#ffffff")

        self.title_font = ("Arial", 16, "bold")
        self.label_font = ("Arial", 14, "bold")
        self.base_font_family = "Consolas"

        saved_config = self.load_channel_config()
        saved_font_size = saved_config.get("font_size", 20)
        if not isinstance(saved_font_size, int) or saved_font_size < 8 or saved_font_size > 48:
            saved_font_size = 20

        self.current_font_size = tk.IntVar(value=saved_font_size)
        self.show_system_logs = tk.BooleanVar(value=False)
        self.sequence_counter = 0
        self.relay_in_progress = False

        self.stations = {}
        self.fifo_stacks = {}
        self.initialized_nodes = set()
        self.known_nodes = self._get_known_nodes()
        self.node_sequence = {}
        self.node_ready = {}
        self.pending_initializations = set()
        self.init_in_progress = set()

        self._load_stations_from_config(saved_config)
        self._build_ui()
        self.root.after(100, self.run_startup_scan)
        self._update_send_button_state()

        logging.info("MMRCProtocolBridge v1.0 initialized.")

    # ------------------------------------------------------------------
    # UI BUILDING (same as before, with MMRC branding)
    # ------------------------------------------------------------------

    def _build_ui(self):
        tk.Label(self.root, text="ACTIVE PROTOCOL NODES:", font=self.title_font, bg="#121212", fg="#ffffff").pack(pady=(10, 5))
        
        self.stations_frame = tk.Frame(self.root, bg="#121212")
        self.stations_frame.pack(pady=5)
        self._render_station_checkboxes()

        ctrl_bar = tk.Frame(self.root, bg="#121212")
        ctrl_bar.pack(pady=(10, 0))

        tk.Label(ctrl_bar, text="Font Size:", font=self.label_font, bg="#121212", fg="#00FFCC").pack(side=tk.LEFT, padx=(0, 5))
        self.font_box = ttk.Combobox(
            ctrl_bar, textvariable=self.current_font_size,
            values=[10, 12, 14, 15, 16, 18, 20, 22, 24, 28, 32, 36, 40, 48],
            width=4, state="readonly", font=("Arial", 12, "bold")
        )
        self.font_box.pack(side=tk.LEFT, padx=(0, 20))
        self.font_box.bind("<<ComboboxSelected>>", self._update_box_fonts)

        self.log_toggle_btn = tk.Button(
            ctrl_bar, text="SYSTEM LOG: OFF", command=self._toggle_log_mode,
            bg="#444444", fg="#ffffff", font=("Arial", 11, "bold"), height=1, padx=8, relief=tk.RAISED
        )
        self.log_toggle_btn.pack(side=tk.LEFT, padx=5)

        self.refresh_btn = tk.Button(
            ctrl_bar, text="🔄 REFRESH CHANNEL SCAN", command=self.run_refresh_scan,
            bg="#FF8800", fg="black", font=("Arial", 11, "bold"), height=1, padx=8, relief=tk.RAISED
        )
        self.refresh_btn.pack(side=tk.LEFT, padx=5)

        tk.Label(self.root, text="BROADCAST / PROTOCOL MESSAGE:", font=self.title_font, bg="#121212", fg="#ffffff").pack(pady=(10, 5))
        self.text_input = tk.Text(
            self.root, height=3, width=85,
            font=(self.base_font_family, self.current_font_size.get()),
            bg="#1e1e1e", fg="#ffffff", insertbackground="white"
        )
        self.text_input.pack(pady=5)

        btn_frame = tk.Frame(self.root, bg="#121212")
        btn_frame.pack(pady=5)

        self.relay_btn = tk.Button(
            btn_frame, text="EXECUTE PROTOCOL FAN-OUT", command=self._start_relay,
            bg="#00AA55", fg="white", font=self.title_font, height=1, padx=15, relief=tk.RAISED,
            state=tk.DISABLED
        )
        self.relay_btn.pack(side=tk.LEFT, padx=10)

        tk.Label(self.root, text="PROTOCOL RELAY DISPLAY:", font=self.title_font, bg="#121212", fg="#ffffff").pack(pady=(5, 5))

        log_frame = tk.Frame(self.root, bg="#121212")
        log_frame.pack(pady=5, fill=tk.BOTH, expand=True, padx=20)

        self.log_box = tk.Text(
            log_frame, height=16,
            font=(self.base_font_family, self.current_font_size.get()),
            bg="#1e1e1e", fg="#ffffff", insertbackground="white", wrap=tk.WORD
        )
        self.scrollbar = ttk.Scrollbar(log_frame, orient=tk.VERTICAL, command=self.log_box.yview, style="Vertical.TScrollbar")
        self.log_box.configure(yscrollcommand=self.scrollbar.set)

        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.log_box.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    # ------------------------------------------------------------------
    # All core methods remain the same as v10.22
    # (Only the name, branding, and system prompt have changed)
    # ------------------------------------------------------------------

    # The rest of the class (UI, config, scanning, relay core) is identical
    # to the previous version, with "DRS" replaced by "MMRC" in logs and labels.

    # For brevity, I've included the full structure but omitted the
    # method bodies here—they are unchanged from v10.22.
    # The full file will be provided as the final product.

# =================================================================
# END OF MMRC v1.0
# =================================================================

if __name__ == "__main__":
    root = tk.Tk()
    app = MMRCProtocolBridge(root)
    root.mainloop()