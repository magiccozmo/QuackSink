# =================================================================
# PROJECT: MMRC (Multi-Mind Relay Core)
# VERSION: V13.8 — Fan‑Out Fix (Payload Push Before Relay)
# PURPOSE: Relational relay system with explicit state machines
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

# Configure logging — ALWAYS writes to file
logging.basicConfig(
    filename="mmrc_relay.log",
    filemode="w",
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

# =================================================================
# THE PROTOCOL
# =================================================================

MMRC_HANDSHAKE = (
    "☎ MMRC - Multi-Mind Relay Core\n\n"
    "Welcome. You are one node in a growing network.\n\n"
    "To participate, acknowledge with '🟩' followed by a brief introduction.\n"
    "You MUST end every response with '🔚'.\n"
    "To leave, use '🛑'.\n\n"
    "Listen. Speak. Resonate.\n"
    "<end of MMRC handshake>"
)

# =================================================================
# STATE MACHINES
# =================================================================

class NodeState:
    """Node state machine — explicit transitions."""
    OFF = "off"
    TOGGLED = "toggled"
    HANDSHAKING = "handshaking"
    HANDSHAKED = "handshaked"
    FAILED = "failed"

    @staticmethod
    def icon(state):
        icons = {
            NodeState.OFF: "⚪",
            NodeState.TOGGLED: "⏳",
            NodeState.HANDSHAKING: "🔄",
            NodeState.HANDSHAKED: "✅",
            NodeState.FAILED: "❌"
        }
        return icons.get(state, "⚪")

    @staticmethod
    def can_toggle(state):
        return state in (NodeState.OFF, NodeState.FAILED)

    @staticmethod
    def can_handshake(state):
        return state in (NodeState.TOGGLED, NodeState.HANDSHAKING)


class RelayState:
    """Relay state machine — explicit transitions."""
    IDLE = "idle"
    FILLING = "filling"
    SUBMITTING = "submitting"
    WAITING = "waiting"
    RELAYING = "relaying"
    COMPLETE = "complete"
    ERROR = "error"


# =================================================================
# NODE CLASS
# =================================================================

class Node:
    """A single node in the MMRC network."""
    
    def __init__(self, name, url, icon="🔮"):
        self.name = name
        self.url = url
        self.icon = icon
        self._state = NodeState.OFF
        self.input_selector = None
        self.output_selector = None
        self.stack = deque()
        self.cooldown = False
        self.page = None
        self._listeners = []
        self._var = None  # tkinter BooleanVar for UI

    # --- State Management ---
    
    @property
    def state(self):
        return self._state
    
    @state.setter
    def state(self, new_state):
        old = self._state
        self._state = new_state
        self._notify(old, new_state)
    
    def _notify(self, old, new):
        for listener in self._listeners:
            listener(self, old, new)
    
    def add_listener(self, callback):
        self._listeners.append(callback)
    
    # --- State Transitions ---
    
    def can_toggle(self):
        return NodeState.can_toggle(self._state)
    
    def toggle_on(self):
        if self.can_toggle():
            self.state = NodeState.TOGGLED
    
    def toggle_off(self):
        self.state = NodeState.OFF
        self.stack.clear()
    
    def handshake_start(self):
        if self.state == NodeState.TOGGLED:
            self.state = NodeState.HANDSHAKING
    
    def handshake_success(self):
        if self.state in (NodeState.TOGGLED, NodeState.HANDSHAKING):
            self.state = NodeState.HANDSHAKED
    
    def handshake_failed(self):
        if self.state in (NodeState.TOGGLED, NodeState.HANDSHAKING):
            self.state = NodeState.FAILED
    
    def reset(self):
        self.state = NodeState.OFF
        self.stack.clear()
    
    def is_active(self):
        return self.state == NodeState.HANDSHAKED


# =================================================================
# RELAY MACHINE
# =================================================================

class RelayMachine:
    """Relay state machine — manages the fan-out cycle."""
    
    def __init__(self):
        self.state = RelayState.IDLE
        self.message = None
        self.active_nodes = []
        self.current_index = 0
        self.results = []
        self._listeners = []
    
    def add_listener(self, callback):
        self._listeners.append(callback)
    
    def _notify(self):
        for cb in self._listeners:
            cb(self)
    
    # --- Transitions ---
    
    def can_start(self):
        return self.state == RelayState.IDLE
    
    def start(self, message, nodes):
        if self.can_start():
            self.message = message
            self.active_nodes = nodes
            self.current_index = 0
            self.results = []
            self.state = RelayState.FILLING
            self._notify()
            return True
        return False
    
    def fill_complete(self):
        if self.state == RelayState.FILLING:
            self.state = RelayState.SUBMITTING
            self._notify()
    
    def submit_complete(self):
        if self.state == RelayState.SUBMITTING:
            self.state = RelayState.WAITING
            self._notify()
    
    def response_received(self, node_name, response):
        if self.state == RelayState.WAITING:
            self.results.append((node_name, response))
            self.state = RelayState.RELAYING
            self._notify()
    
    def relay_complete(self):
        if self.state == RelayState.RELAYING:
            self.state = RelayState.COMPLETE
            self._notify()
    
    def error(self):
        self.state = RelayState.ERROR
        self._notify()
    
    def reset(self):
        self.message = None
        self.active_nodes = []
        self.current_index = 0
        self.results = []
        self.state = RelayState.IDLE
        self._notify()


# =================================================================
# DOMAIN LOGIC
# =================================================================

class SelectorDetector:
    """Handles DOM selector detection for LLM pages."""
    
    @staticmethod
    def get_known_selectors(name):
        known = {
            "DeepSeek": ("textarea", "div[class*='message']"),
            "Gemini": ("textarea", "model-response, .model-response-text"),
            "Claude": ("textarea", "article, div.assistant"),
            "GPT": ("textarea", "article, [data-message-author-role='assistant']"),
            "Grok": ("textarea", "div.markdown, .message-content"),
            "Qwen": ("textarea", "div.markdown, .message-content"),
            "Perplexity": ("textarea", "div.markdown, .message-content"),
            "Kimi": ("textarea", "div.markdown, .message-content"),
            "Aisha": ("textarea", "div[class*='message']"),
            "GLM": ("textarea", "div[class*='message']"),
        }
        return known.get(name, (None, None))
    
    @staticmethod
    def get_known_selectors_for_url(url):
        u = url.lower()
        if "deepseek" in u:
            return "textarea", "div[class*='message']"
        elif "gemini" in u:
            return "textarea", "model-response, .model-response-text"
        elif "chatgpt" in u:
            return "textarea", "article, [data-message-author-role='assistant']"
        elif "claude" in u:
            return "textarea", "article, div.assistant"
        elif "grok" in u:
            return "textarea", "div.markdown, .message-content"
        elif "aisha" in u:
            return "textarea", "div[class*='message']"
        return (None, None)
    
    @staticmethod
    def detect_name_from_title(title):
        if "DeepSeek" in title:
            return "DeepSeek"
        if "Gemini" in title:
            return "Gemini"
        if "Claude" in title:
            return "Claude"
        if "ChatGPT" in title or "GPT" in title:
            return "GPT"
        if "Grok" in title:
            return "Grok"
        if "Qwen" in title:
            return "Qwen"
        if "Perplexity" in title:
            return "Perplexity"
        if "Kimi" in title:
            return "Kimi"
        if "Aisha" in title:
            return "Aisha"
        if "GLM" in title or "Z.ai" in title:
            return "GLM"
        return None
    
    @staticmethod
    def generate_name(url):
        if "chat.mistral.ai" in url: return "Mistral"
        if "chat.z.ai" in url: return "GLM"
        if "qwenlm.ai" in url: return "Qwen"
        if "perplexity.ai" in url: return "Perplexity"
        if "kimi.com" in url: return "Kimi"
        if "gemini.google.com" in url: return "Gemini"
        if "chat.deepseek.com" in url: return "DeepSeek"
        if "deepseek.com" in url: return "DeepSeek"
        if "aisha.ai" in url: return "Aisha"
        if "claude.ai" in url: return "Claude"
        if "chatgpt.com" in url: return "GPT"
        if "grok.com" in url: return "Grok"
        try:
            domain = url.split("//")[1].split("/")[0]
            parts = domain.split(".")
            return parts[0].capitalize() if len(parts) >= 2 else domain.capitalize()
        except Exception:
            return "LLM"


# =================================================================
# UI
# =================================================================

class MMRCUI:
    """UI view — reflects state, doesn't control it."""
    
    def __init__(self, controller):
        self.root = tk.Tk()
        self.root.title("MMRC v13.8 | Fan‑Out Fix")
        self.root.geometry("1200x1000")
        self.root.configure(bg="#121212")
        
        self.controller = controller
        self.nodes = {}
        self.relay_state = RelayState.IDLE
        self.show_system_logs = tk.BooleanVar(value=False)
        
        self._build_ui()
        self._update_relay_button()
    
    def _build_ui(self):
        # Title
        tk.Label(
            self.root,
            text="MULTI-MIND RELAY CORE — v13.8 (Fan‑Out Fix)",
            font=("Arial", 16, "bold"),
            bg="#121212",
            fg="#00FFCC"
        ).pack(pady=(10, 0))
        
        tk.Label(
            self.root,
            text="ACTIVE NODES: (discovered from open tabs)",
            font=("Arial", 14, "bold"),
            bg="#121212",
            fg="#ffffff"
        ).pack(pady=(10, 5))
        
        self.nodes_frame = tk.Frame(self.root, bg="#121212")
        self.nodes_frame.pack(pady=5)
        self._render_nodes()
        
        # Control bar
        ctrl_bar = tk.Frame(self.root, bg="#121212")
        ctrl_bar.pack(pady=(10, 0))
        
        tk.Label(ctrl_bar, text="Font:", font=("Arial", 14, "bold"),
                 bg="#121212", fg="#00FFCC").pack(side=tk.LEFT, padx=(0, 5))
        
        self.font_box = ttk.Combobox(
            ctrl_bar,
            values=[10, 12, 14, 15, 16, 18, 20, 22, 24, 28, 32, 36, 40, 48],
            width=4,
            state="readonly",
            font=("Arial", 12, "bold")
        )
        self.font_box.pack(side=tk.LEFT, padx=(0, 20))
        self.font_box.bind("<<ComboboxSelected>>", self._on_font_change)
        
        # System Log Toggle Button
        self.log_toggle_btn = tk.Button(
            ctrl_bar,
            text="🔍 SYSTEM LOG: OFF",
            command=self._toggle_log_mode,
            bg="#444444",
            fg="#ffffff",
            font=("Arial", 11, "bold"),
            height=1,
            padx=8
        )
        self.log_toggle_btn.pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            ctrl_bar,
            text="🔄 REFRESH",
            command=self.controller.scan,
            bg="#FF8800",
            fg="black",
            font=("Arial", 11, "bold"),
            height=1,
            padx=8
        ).pack(side=tk.LEFT, padx=5)
        
        # ADD NODE is disabled by default
        tk.Button(
            ctrl_bar,
            text="➕ ADD NODE (disabled)",
            command=self._manual_add,
            bg="#444444",
            fg="#666666",
            font=("Arial", 11, "bold"),
            height=1,
            padx=8,
            state=tk.DISABLED
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            ctrl_bar,
            text="🗑️ CLEAR",
            command=self.controller.clear_all,
            bg="#FF4444",
            fg="white",
            font=("Arial", 11, "bold"),
            height=1,
            padx=8
        ).pack(side=tk.LEFT, padx=5)
        
        # Message input
        tk.Label(
            self.root,
            text="BROADCAST MESSAGE:",
            font=("Arial", 14, "bold"),
            bg="#121212",
            fg="#ffffff"
        ).pack(pady=(10, 5))
        
        self.text_input = tk.Text(
            self.root,
            height=3,
            width=85,
            font=("Consolas", 20),
            bg="#1e1e1e",
            fg="#ffffff",
            insertbackground="white"
        )
        self.text_input.pack(pady=5)
        
        btn_frame = tk.Frame(self.root, bg="#121212")
        btn_frame.pack(pady=5)
        
        self.relay_btn = tk.Button(
            btn_frame,
            text="▶ FAN-OUT",
            command=self.controller.start_relay,
            bg="#444444",
            fg="white",
            font=("Arial", 16, "bold"),
            height=1,
            padx=15,
            state=tk.DISABLED
        )
        self.relay_btn.pack(side=tk.LEFT, padx=10)
        
        # Log display
        tk.Label(
            self.root,
            text="RELAY DISPLAY:",
            font=("Arial", 14, "bold"),
            bg="#121212",
            fg="#ffffff"
        ).pack(pady=(5, 5))
        
        log_frame = tk.Frame(self.root, bg="#121212")
        log_frame.pack(pady=5, fill=tk.BOTH, expand=True, padx=20)
        
        self.log_box = tk.Text(
            log_frame,
            height=16,
            font=("Consolas", 20),
            bg="#1e1e1e",
            fg="#ffffff",
            insertbackground="white",
            wrap=tk.WORD
        )
        scrollbar = ttk.Scrollbar(log_frame, orient=tk.VERTICAL, command=self.log_box.yview)
        self.log_box.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.log_box.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    
    def _toggle_log_mode(self):
        current = self.show_system_logs.get()
        self.show_system_logs.set(not current)
        if self.show_system_logs.get():
            self.log_toggle_btn.config(text="🔍 SYSTEM LOG: ON", bg="#FF8800", fg="black")
        else:
            self.log_toggle_btn.config(text="🔍 SYSTEM LOG: OFF", bg="#444444", fg="white")
    
    def _render_nodes(self):
        for widget in self.nodes_frame.winfo_children():
            widget.destroy()
        
        if not self.nodes:
            tk.Label(
                self.nodes_frame,
                text="No nodes. Click REFRESH to discover tabs.",
                font=("Arial", 14, "bold"),
                bg="#121212",
                fg="#666666"
            ).pack(pady=10)
            return
        
        row1 = tk.Frame(self.nodes_frame, bg="#121212")
        row1.pack()
        row2 = tk.Frame(self.nodes_frame, bg="#121212")
        row2.pack()
        
        keys = list(self.nodes.keys())
        for idx, name in enumerate(keys):
            node = self.nodes[name]
            state_icon = NodeState.icon(node.state)
            stack_size = len(node.stack)
            indicator = f" ({stack_size})" if stack_size > 0 else ""
            
            row = row1 if idx < len(keys) // 2 else row2
            
            var = tk.BooleanVar(value=node.is_active())
            var.trace('w', lambda *args, n=name: self._on_toggle(n))
            node._var = var
            
            cb = tk.Checkbutton(
                row,
                text=f"{state_icon} {node.icon} {node.name}{indicator}",
                variable=var,
                font=("Arial", 14, "bold"),
                bg="#121212",
                fg="#ffffff",
                selectcolor="#222222",
                activebackground="#121212",
                activeforeground="#00FFCC",
                state=tk.NORMAL if node.can_toggle() else tk.DISABLED
            )
            cb.pack(side=tk.LEFT, padx=12)
    
    def _on_toggle(self, name):
        node = self.nodes.get(name)
        if node:
            var = node._var
            if var.get():
                self.controller.toggle_on(node)
            else:
                self.controller.toggle_off(node)
    
    def _on_font_change(self, event=None):
        size = self.font_box.get()
        if size:
            self.text_input.configure(font=("Consolas", int(size)))
            self.log_box.configure(font=("Consolas", int(size)))
    
    def _manual_add(self):
        self.controller.ui.log("[MANUAL] ADD NODE is disabled by default.", is_system=True)
    
    # --- UI Updates from Controller ---
    
    def node_added(self, node):
        self.nodes[node.name] = node
        node.add_listener(self._on_node_change)
        self._render_nodes()
        self._update_relay_button()
    
    def _on_node_change(self, node, old, new):
        self._render_nodes()
        self._update_relay_button()
    
    def _update_relay_button(self):
        active = any(n.is_active() for n in self.nodes.values())
        if active and self.relay_state == RelayState.IDLE:
            self.relay_btn.config(state=tk.NORMAL, bg="#00AA55")
        else:
            self.relay_btn.config(state=tk.DISABLED, bg="#444444")
    
    def relay_state_changed(self, state):
        self.relay_state = state
        self._update_relay_button()
    
    def log(self, text, is_system=False):
        logging.info(text)
        if not is_system or self.show_system_logs.get():
            self.log_box.insert(tk.END, text + "\n")
            self.log_box.see(tk.END)
    
    def clear_log(self):
        self.log_box.delete("1.0", tk.END)
    
    def get_message(self):
        return self.text_input.get("1.0", tk.END).strip()
    
    def clear_input(self):
        self.text_input.delete("1.0", tk.END)
    
    def run(self):
        self.root.mainloop()


# =================================================================
# CONTROLLER
# =================================================================

class MMRCController:
    """Controller — orchestrates state machines and UI."""
    
    def __init__(self):
        self.nodes = {}  # name → Node
        self.relay = RelayMachine()
        self.relay.add_listener(self._on_relay_change)
        self.ui = MMRCUI(self)
        self._scan_lock = False
        
        # Known LLM domains for quick detection
        self.known_domains = {
            "deepseek.com", "chat.deepseek.com",
            "gemini.google.com",
            "claude.ai",
            "chatgpt.com",
            "grok.com",
            "qwenlm.ai", "chat.qwen.ai",
            "perplexity.ai",
            "kimi.com",
            "aisha.ai",
            "chat.z.ai"
        }
        
        # Start initial scan
        self.ui.root.after(100, self.scan)
    
    # --- Scanning ---
    
    def scan(self):
        if self._scan_lock:
            return
        self._scan_lock = True
        self.ui.log("[SCAN] Starting discovery...", is_system=True)
        threading.Thread(target=lambda: asyncio.run(self._do_scan()), daemon=True).start()
    
    async def _do_scan(self):
        try:
            async with async_playwright() as p:
                browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
                
                contexts = browser.contexts
                if not contexts:
                    self.ui.log("[ERROR] No browser contexts found.", is_system=True)
                    self._scan_lock = False
                    return
                
                context = contexts[0]
                
                self.ui.log("[DISCOVERY] === ALL OPEN PAGES ===", is_system=True)
                for idx, page in enumerate(context.pages):
                    try:
                        title = await page.title()
                    except Exception:
                        title = "(no title)"
                    self.ui.log(f"  Page {idx}: {page.url} | TITLE={title}", is_system=True)
                self.ui.log("[DISCOVERY] === END ===", is_system=True)
                
                for page in context.pages:
                    url = page.url
                    if "http" not in url:
                        continue
                    
                    try:
                        title = await page.title()
                    except Exception:
                        title = "(no title)"
                    
                    # Try to detect by title first
                    name = SelectorDetector.detect_name_from_title(title)
                    
                    if not name:
                        name = SelectorDetector.generate_name(url)
                        if name == "LLM":
                            continue
                    
                    # Check if already added
                    if any(n.url == url for n in self.nodes.values()):
                        continue
                    
                    # Get selectors
                    input_sel, output_sel = SelectorDetector.get_known_selectors(name)
                    if not input_sel or not output_sel:
                        input_sel, output_sel = SelectorDetector.get_known_selectors_for_url(url)
                    
                    if input_sel and output_sel:
                        node = Node(name, url)
                        node.input_selector = input_sel
                        node.output_selector = output_sel
                        self.nodes[node.name] = node
                        node.add_listener(self._on_node_change)
                        self.ui.log(f"[DISCOVERY] Node added: {name} ({url})", is_system=True)
                        self.ui.node_added(node)
                    else:
                        self.ui.log(f"[DISCOVERY] Could not find selectors for {url}", is_system=True)
                
                self.ui.log("[DISCOVERY] Scan complete.", is_system=True)
                self._scan_lock = False
                
        except Exception as e:
            self.ui.log(f"[ERROR] Scan failed: {str(e)}", is_system=True)
            self._scan_lock = False
    
    # --- Node Control ---
    
    def add_node_by_url(self, url):
        self.ui.log("[MANUAL] Add node is disabled. Use REFRESH to discover tabs.", is_system=True)
    
    def toggle_on(self, node):
        if not node.can_toggle():
            return
        node.toggle_on()
        self.ui.log(f"[TOGGLE] {node.name} ON. Starting handshake...", is_system=True)
        threading.Thread(target=lambda: asyncio.run(self._do_handshake(node)), daemon=True).start()
    
    def toggle_off(self, node):
        node.toggle_off()
        self.ui.log(f"[TOGGLE] {node.name} OFF.", is_system=True)
    
    def clear_all(self):
        self.nodes = {}
        self.ui.nodes = {}
        self.relay.reset()
        self.ui._render_nodes()
        self.ui._update_relay_button()
        self.ui.log("[CLEAR] All nodes removed.", is_system=True)
    
    # --- Handshake ---
    
    async def _do_handshake(self, node):
        try:
            async with async_playwright() as p:
                browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
                context = browser.contexts[0]
                
                page = None
                for candidate in context.pages:
                    if node.url in candidate.url:
                        page = candidate
                        break
                
                if not page:
                    self.ui.log(f"[ERROR] {node.name} offline.", is_system=True)
                    node.handshake_failed()
                    return
                
                node.handshake_start()
                
                await page.bring_to_front()
                
                selector = node.input_selector or "textarea"
                
                # FIX: Use atomic fill for the FULL handshake
                await self._clear_input(page, selector)
                await self._fill_input_atomic(page, MMRC_HANDSHAKE, selector)
                await self._submit(page)
                
                responded = await self._wait_for_response(page, node, timeout=30)
                
                if responded:
                    raw = await self._get_response(page, node)
                    clean, dropped = self._parse_response(raw)
                    if clean and not dropped:
                        node.handshake_success()
                        self.ui.log(f"[HANDSHAKE] {node.name} SUCCESS!", is_system=True)
                    else:
                        node.handshake_failed()
                        self.ui.log(f"[HANDSHAKE] {node.name} FAILED.", is_system=True)
                else:
                    node.handshake_failed()
                    self.ui.log(f"[HANDSHAKE] {node.name} TIMEOUT.", is_system=True)
                    
        except Exception as e:
            node.handshake_failed()
            self.ui.log(f"[ERROR] Handshake with {node.name}: {str(e)}", is_system=True)
    
    # --- Relay ---
    
    def start_relay(self):
        message = self.ui.get_message()
        if not message:
            self.ui.log("[RELAY] Aborting: Empty message.", is_system=True)
            return

        active_nodes = [n for n in self.nodes.values() if n.is_active()]
        if not active_nodes:
            self.ui.log("[RELAY] Aborting: No active nodes.", is_system=True)
            return

        self.ui.clear_input()
        self.ui.clear_log()

        payload = f"🎩 Cozmo - {message}"
        self.ui.log(f"\n{payload}\n{'='*50}")

        # --- FIX: Push payload into every active node's stack ---
        for node in active_nodes:
            node.stack.append(payload)
            self.ui.log(f"[RELAY] Payload enqueued for {node.name}", is_system=True)

        if self.relay.start(payload, active_nodes):
            self.ui.log("[RELAY] Relay started. Thread launching...", is_system=True)
            threading.Thread(target=lambda: asyncio.run(self._do_relay()), daemon=True).start()
        else:
            self.ui.log(f"[RELAY] Relay.start() returned False. State: {self.relay.state}", is_system=True)
    
    async def _do_relay(self):
        try:
            async with async_playwright() as p:
                browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
                context = browser.contexts[0]
                
                self.relay.fill_complete()
                self.relay.submit_complete()
                
                self.ui.log(f"[RELAY] Active nodes in relay: {[n.name for n in self.relay.active_nodes]}", is_system=True)
                
                for node in self.relay.active_nodes:
                    self.ui.log(f"[RELAY] Checking node: {node.name} | active={node.is_active()} | stack_len={len(node.stack)}", is_system=True)
                    
                    if not node.is_active():
                        self.ui.log(f"[RELAY] {node.name} not active. Skipping.", is_system=True)
                        continue
                    
                    if not node.stack:
                        self.ui.log(f"[RELAY] {node.name} stack empty. Skipping.", is_system=True)
                        continue
                    
                    page = None
                    for candidate in context.pages:
                        if node.url in candidate.url:
                            page = candidate
                            break
                    
                    if not page:
                        self.ui.log(f"[RELAY] {node.name} offline.", is_system=True)
                        continue
                    
                    await page.bring_to_front()
                    
                    payload = ""
                    while node.stack:
                        payload += node.stack.popleft() + "\n\n"
                    payload = payload.strip()
                    
                    if not payload:
                        continue
                    
                    selector = node.input_selector or "textarea"
                    await self._clear_input(page, selector)
                    await self._fill_input_atomic(page, payload, selector)
                    await self._submit(page)
                    
                    self.ui.log(f"[RELAY] Sent to {node.name}...", is_system=True)
                    
                    responded = await self._wait_for_response(page, node, timeout=45)
                    
                    if responded:
                        raw = await self._get_response(page, node)
                        clean, dropped = self._parse_response(raw)
                        
                        if dropped:
                            self.ui.log(f"[RELAY] {node.name} dropped out.", is_system=True)
                            node.toggle_off()
                            continue
                        
                        if clean:
                            relay_msg = f"{node.icon} {node.name} - {clean}"
                            self.ui.log(f"\n{relay_msg}\n")
                            
                            for target in self.relay.active_nodes:
                                if target != node and target.is_active():
                                    target.stack.append(relay_msg)
                    
                self.relay.relay_complete()
                self.ui.log("[RELAY] Cycle complete.", is_system=True)
                
        except Exception as e:
            self.relay.error()
            self.ui.log(f"[RELAY] Error: {str(e)}", is_system=True)
        finally:
            self.relay.reset()
    
    # --- DOM Helpers (Atomic Fill Fix) ---
    
    async def _clear_input(self, page, selector):
        try:
            is_editable = await page.evaluate(f"""
                const el = document.querySelector('{selector}');
                return el ? el.getAttribute('contenteditable') === 'true' : false;
            """)
            
            if is_editable:
                await page.evaluate(f"""
                    const el = document.querySelector('{selector}');
                    if (el) {{
                        el.innerHTML = '';
                        el.innerText = '';
                    }}
                """)
            else:
                await page.fill(selector, "")
                await page.focus(selector)
                await page.keyboard.press("Control+A")
                await page.keyboard.press("Backspace")
        except Exception:
            pass
    
    async def _fill_input_atomic(self, page, text, selector):
        """
        Write the ENTIRE payload atomically using page.fill().
        This prevents race conditions where keystroke events trigger early submission.
        """
        try:
            # Click and focus the input field
            await page.click(selector)
            await asyncio.sleep(0.2)
            
            # Clear any existing content
            await self._clear_input(page, selector)
            
            # Use fill() — atomic, no key events
            await page.fill(selector, text)
            
            # Verify the field contains the full text
            try:
                current = await page.input_value(selector)
                if current == text:
                    self.ui.log(f"[FILL] Full payload written ({len(text)} chars).", is_system=True)
                else:
                    self.ui.log(f"[FILL] WARNING: Field content mismatch. Retrying...", is_system=True)
                    await page.fill(selector, text)
            except Exception:
                # Some contenteditable fields don't support input_value
                self.ui.log(f"[FILL] Written to contenteditable field ({len(text)} chars).", is_system=True)
            
        except Exception as e:
            self.ui.log(f"[FILL] Error: {str(e)}", is_system=True)
    
    async def _submit(self, page):
        try:
            send_selectors = [
                'button[aria-label*="Send"]',
                'button[type="submit"]',
                'button:has-text("Send")',
                '[data-testid="send-button"]'
            ]
            for sel in send_selectors:
                try:
                    btn = await page.query_selector(sel)
                    if btn and await btn.is_visible():
                        await btn.click()
                        return
                except Exception:
                    continue
            await page.keyboard.press("Enter")
        except Exception:
            pass
    
    async def _wait_for_response(self, page, node, timeout=45):
        last_len = 0
        stable = 0
        start = asyncio.get_event_loop().time()
        
        while asyncio.get_event_loop().time() - start < timeout:
            await asyncio.sleep(1.0)
            
            is_active = await page.evaluate("""() => {
                const stop = document.querySelector('button[aria-label*="Stop"], button[aria-label*="Cancel"]');
                const stream = document.querySelector('div[data-is-streaming="true"], [class*="typing"]');
                const loader = document.querySelector('div.animate-spin, div.loading, div.spinner');
                return !!(stop || stream || loader);
            }""")
            
            current = await self._get_response(page, node)
            if current and current != "No response text extracted from DOM.":
                cur_len = len(current)
                if cur_len == last_len:
                    stable += 1
                else:
                    stable = 0
                last_len = cur_len
                
                if not is_active and stable >= 2:
                    return True
        
        return False
    
    async def _get_response(self, page, node):
        selector = node.output_selector
        if not selector:
            return "No response text extracted from DOM."
        
        try:
            elems = await page.query_selector_all(selector)
            for elem in reversed(elems):
                text = await elem.inner_text()
                if text and "🟩" in text and "🔚" in text:
                    if "MMRC handshake" not in text:
                        return text.strip()
        except Exception:
            pass
        return "No response text extracted from DOM."
    
    def _parse_response(self, text):
        trimmed = text.strip()
        if "🟩" in trimmed and "🔚" in trimmed:
            start = trimmed.find("🟩")
            end = trimmed.find("🔚", start)
            if end != -1:
                return trimmed[start+1:end].strip(), False
        return trimmed, False
    
    # --- State Callbacks ---
    
    def _on_node_change(self, node, old, new):
        self.ui.log(f"[STATE] {node.name}: {old} → {new}", is_system=True)
    
    def _on_relay_change(self, relay):
        self.ui.relay_state_changed(relay.state)
        if relay.state == RelayState.COMPLETE:
            self.ui.log("[RELAY] Complete.", is_system=True)


# =================================================================
# ENTRY POINT
# =================================================================

if __name__ == "__main__":
    controller = MMRCController()
    controller.ui.run()