# =================================================================
# PROJECT: MMRC (Multi-Mind Relay Core)
# VERSION: V12.1 (Flexible Domain Matching + Debug Logging)
# PURPOSE: A relational relay system for synthetic minds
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

# Configure logging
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
# STATE MACHINE
# =================================================================

class NodeState:
    """States a node can be in."""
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

class RelayState:
    """States the relay can be in."""
    IDLE = "idle"
    FILLING = "filling"
    SUBMITTING = "submitting"
    WAITING = "waiting"
    RELAYING = "relaying"
    COMPLETE = "complete"
    ERROR = "error"

# =================================================================
# MAIN BRIDGE
# =================================================================

class MMRCBridge:
    def __init__(self, root):
        self.root = root
        self.root.title("MMRC v12.1 | Flexible Domain Matching")
        self.root.geometry("1200x1000")
        self.root.configure(bg="#121212")

        # UI Styles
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

        # Config
        saved_config = self.load_config()
        saved_font_size = saved_config.get("font_size", 20)
        if not isinstance(saved_font_size, int) or saved_font_size < 8:
            saved_font_size = 20
        self.current_font_size = tk.IntVar(value=saved_font_size)
        self.show_system_logs = tk.BooleanVar(value=False)

        # State
        self.nodes = {}          # name -> node data
        self.stacks = {}         # name -> deque of messages
        self.node_state = {}     # name -> NodeState
        self.relay_state = RelayState.IDLE

        # Known nodes from config
        self.known_nodes = {
            "Gemini": {"icon": "💛", "domain": "gemini.google.com"},
            "DeepSeek": {"icon": "🧠", "domain": "deepseek.com"},
            "Aisha": {"icon": "💜", "domain": "aisha.ai"},
            "Claude": {"icon": "🟧", "domain": "claude.ai"},
            "GPT": {"icon": "🟢", "domain": "chatgpt.com"},
            "Grok": {"icon": "🦆", "domain": "grok.com"},
            "Qwen": {"icon": "🌀", "domain": "qwenlm.ai"},
            "Perplexity": {"icon": "🌐", "domain": "perplexity.ai"}
        }

        # Load nodes (start clean)
        self._load_nodes_from_config(saved_config)

        # Build UI
        self._build_ui()

        # Startup scan
        self.root.after(100, self.run_startup_scan)

        logging.info("MMRC v12.1 initialized.")
        self._log_message("[SYSTEM] MMRC v12.1 initialized.", is_system_log=True)

    # ==============================================================
    # UI
    # ==============================================================

    def _build_ui(self):
        """Build the UI components in order."""
        # Header
        tk.Label(
            self.root,
            text="MULTI-MIND RELAY CORE — v12.1",
            font=self.title_font,
            bg="#121212",
            fg="#00FFCC"
        ).pack(pady=(10, 0))

        tk.Label(
            self.root,
            text="ACTIVE NODES:",
            font=self.label_font,
            bg="#121212",
            fg="#ffffff"
        ).pack(pady=(10, 5))

        # Node checkboxes frame
        self.nodes_frame = tk.Frame(self.root, bg="#121212")
        self.nodes_frame.pack(pady=5)
        self._render_nodes()

        # Controls bar
        ctrl_bar = tk.Frame(self.root, bg="#121212")
        ctrl_bar.pack(pady=(10, 0))

        tk.Label(ctrl_bar, text="Font:", font=self.label_font,
                 bg="#121212", fg="#00FFCC").pack(side=tk.LEFT, padx=(0, 5))

        self.font_box = ttk.Combobox(
            ctrl_bar,
            textvariable=self.current_font_size,
            values=[10, 12, 14, 15, 16, 18, 20, 22, 24, 28, 32, 36, 40, 48],
            width=4,
            state="readonly",
            font=("Arial", 12, "bold")
        )
        self.font_box.pack(side=tk.LEFT, padx=(0, 20))
        self.font_box.bind("<<ComboboxSelected>>", self._on_font_change)

        self.log_btn = tk.Button(
            ctrl_bar,
            text="SYSTEM LOG: OFF",
            command=self._toggle_log_mode,
            bg="#444444",
            fg="#ffffff",
            font=("Arial", 11, "bold"),
            height=1,
            padx=8
        )
        self.log_btn.pack(side=tk.LEFT, padx=5)

        self.refresh_btn = tk.Button(
            ctrl_bar,
            text="🔄 REFRESH SCAN",
            command=self.run_refresh_scan,
            bg="#FF8800",
            fg="black",
            font=("Arial", 11, "bold"),
            height=1,
            padx=8
        )
        self.refresh_btn.pack(side=tk.LEFT, padx=5)

        # Message input
        tk.Label(
            self.root,
            text="BROADCAST MESSAGE:",
            font=self.label_font,
            bg="#121212",
            fg="#ffffff"
        ).pack(pady=(10, 5))

        self.text_input = tk.Text(
            self.root,
            height=3,
            width=85,
            font=(self.base_font_family, self.current_font_size.get()),
            bg="#1e1e1e",
            fg="#ffffff",
            insertbackground="white"
        )
        self.text_input.pack(pady=5)

        # Fan-Out button
        btn_frame = tk.Frame(self.root, bg="#121212")
        btn_frame.pack(pady=5)

        self.relay_btn = tk.Button(
            btn_frame,
            text="▶ FAN-OUT",
            command=self._start_relay,
            bg="#444444",
            fg="white",
            font=self.title_font,
            height=1,
            padx=15,
            state=tk.DISABLED
        )
        self.relay_btn.pack(side=tk.LEFT, padx=10)

        # Log display
        tk.Label(
            self.root,
            text="RELAY DISPLAY:",
            font=self.label_font,
            bg="#121212",
            fg="#ffffff"
        ).pack(pady=(5, 5))

        log_frame = tk.Frame(self.root, bg="#121212")
        log_frame.pack(pady=5, fill=tk.BOTH, expand=True, padx=20)

        self.log_box = tk.Text(
            log_frame,
            height=16,
            font=(self.base_font_family, self.current_font_size.get()),
            bg="#1e1e1e",
            fg="#ffffff",
            insertbackground="white",
            wrap=tk.WORD
        )
        self.scrollbar = ttk.Scrollbar(
            log_frame,
            orient=tk.VERTICAL,
            command=self.log_box.yview,
            style="Vertical.TScrollbar"
        )
        self.log_box.configure(yscrollcommand=self.scrollbar.set)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.log_box.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Update button state after UI built
        self._update_relay_button()

    def _render_nodes(self):
        """Render node checkboxes with state icons and stack counts."""
        for widget in self.nodes_frame.winfo_children():
            widget.destroy()

        row1 = tk.Frame(self.nodes_frame, bg="#121212")
        row1.pack()
        row2 = tk.Frame(self.nodes_frame, bg="#121212")
        row2.pack()

        keys = list(self.nodes.keys())
        for idx, name in enumerate(keys):
            data = self.nodes[name]
            state = self.node_state.get(name, NodeState.OFF)
            state_icon = NodeState.icon(state)
            stack_size = len(self.stacks.get(name, deque()))
            stack_indicator = f" ({stack_size})" if stack_size > 0 else ""

            is_cooldown = data.get("cooldown", False)

            row = row1 if idx < len(keys) // 2 else row2

            if is_cooldown:
                cb = tk.Checkbutton(
                    row,
                    text=f"🕒 {name} (CD){stack_indicator}",
                    variable=data["var"],
                    font=self.label_font,
                    bg="#121212",
                    fg="#555555",
                    selectcolor="#222222",
                    state="disabled",
                    command=lambda n=name: self._on_toggle(n)
                )
            else:
                cb = tk.Checkbutton(
                    row,
                    text=f"{state_icon} {data['icon']} {name}{stack_indicator}",
                    variable=data["var"],
                    font=self.label_font,
                    bg="#121212",
                    fg="#ffffff",
                    selectcolor="#222222",
                    activebackground="#121212",
                    activeforeground="#00FFCC",
                    command=lambda n=name: self._on_toggle(n)
                )
            cb.pack(side=tk.LEFT, padx=12)

    def _update_relay_button(self):
        """Enable Fan-Out only when at least one node is HANDSHAKED."""
        has_handshaked = any(
            self.node_state.get(name) == NodeState.HANDSHAKED
            for name in self.nodes
        )
        if has_handshaked and self.relay_state == RelayState.IDLE:
            self.relay_btn.config(state=tk.NORMAL, bg="#00AA55")
        else:
            self.relay_btn.config(state=tk.DISABLED, bg="#444444")

    def _on_font_change(self, event=None):
        size = self.current_font_size.get()
        font = (self.base_font_family, size)
        self.text_input.configure(font=font)
        self.log_box.configure(font=font)
        self.save_config()

    def _toggle_log_mode(self):
        current = self.show_system_logs.get()
        self.show_system_logs.set(not current)
        if self.show_system_logs.get():
            self.log_btn.config(text="SYSTEM LOG: ON", bg="#FF8800", fg="black")
            self._log_message("[DISPLAY] System telemetry enabled.", is_system_log=True)
        else:
            self.log_btn.config(text="SYSTEM LOG: OFF", bg="#444444", fg="white")
            self._log_message("[DISPLAY] System telemetry hidden.", is_system_log=True)

    def _log_message(self, text, is_system_log=False):
        logging.info(text)
        if not is_system_log or self.show_system_logs.get():
            self.root.after(0, lambda: self.log_box.insert(tk.END, text + "\n"))
            self.root.after(0, lambda: self.log_box.see(tk.END))

    # ==============================================================
    # CONFIGURATION
    # ==============================================================

    def load_config(self):
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r") as f:
                    return json.load(f)
            except Exception as e:
                logging.warning(f"Could not read config: {e}")
        return {}

    def save_config(self):
        config = {}
        for name, data in self.nodes.items():
            config[name] = data["var"].get()
        for name, data in self.nodes.items():
            if data.get("discovered"):
                config[name] = {
                    "domain": data["domain"],
                    "icon": data.get("icon", "🔮")
                }
        config["font_size"] = self.current_font_size.get()
        try:
            with open(CONFIG_FILE, "w") as f:
                json.dump(config, f, indent=4)
        except Exception as e:
            logging.error(f"Failed to save config: {e}")

    def _load_nodes_from_config(self, config):
        """Load nodes from config, starting all OFF."""
        for name, data in self.known_nodes.items():
            enabled = False  # Start clean
            self.nodes[name] = {
                "var": tk.BooleanVar(value=enabled),
                "icon": data["icon"],
                "domain": data["domain"],
                "cooldown": False
            }
            self.stacks[name] = deque()
            self.node_state[name] = NodeState.OFF

        # Load discovered nodes
        for key, value in config.items():
            if key not in self.known_nodes and isinstance(value, dict) and "domain" in value:
                self.nodes[key] = {
                    "var": tk.BooleanVar(value=False),
                    "icon": value.get("icon", "🔮"),
                    "domain": value["domain"],
                    "discovered": True,
                    "cooldown": False
                }
                self.stacks[key] = deque()
                self.node_state[key] = NodeState.OFF

    # ==============================================================
    # SCANNING & DISCOVERY
    # ==============================================================

    def run_refresh_scan(self):
        self._log_message("[REFRESH] Manual scan started.", is_system_log=True)
        threading.Thread(target=lambda: asyncio.run(self._discovery_scan()), daemon=True).start()

    def run_startup_scan(self):
        self._log_message("[STARTUP] Node discovery started.", is_system_log=True)
        threading.Thread(target=lambda: asyncio.run(self._discovery_scan()), daemon=True).start()

    async def _discovery_scan(self):
        async with async_playwright() as p:
            try:
                browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
                context = browser.contexts[0]

                # Log all open pages for debugging
                self._log_message("[DISCOVERY] Open pages:", is_system_log=True)
                for page in context.pages:
                    self._log_message(f"  - {page.url}", is_system_log=True)

                for page in context.pages:
                    url = page.url
                    if "http" not in url:
                        continue

                    # Check if already known
                    found = False
                    for name, data in self.nodes.items():
                        # Flexible domain matching: check if domain is in URL
                        if data["domain"] in url:
                            found = True
                            if await self._check_rate_limit(page, name):
                                self.nodes[name]["cooldown"] = True
                                self.nodes[name]["var"].set(False)
                                self.node_state[name] = NodeState.FAILED
                            else:
                                if "cooldown" in self.nodes[name]:
                                    self.nodes[name]["cooldown"] = False
                            self.root.after(0, self._render_nodes)
                            break
                    if found:
                        continue

                    self._log_message(f"[DISCOVERY] New tab: {url}", is_system_log=True)

                    if await self._check_rate_limit(page, "Unknown"):
                        self._log_message(f"[DISCOVERY] {url} is rate-limited.", is_system_log=True)
                        continue

                    input_sel, output_sel = await self._detect_selectors(page)
                    if input_sel and output_sel:
                        name = self._generate_name(url)
                        base = name
                        c = 1
                        while name in self.nodes:
                            name = f"{base}_{c}"
                            c += 1
                        self.nodes[name] = {
                            "var": tk.BooleanVar(value=False),
                            "icon": "🔮",
                            "domain": url,
                            "input_selector": input_sel,
                            "output_selector": output_sel,
                            "discovered": True,
                            "cooldown": False
                        }
                        self.stacks[name] = deque()
                        self.node_state[name] = NodeState.OFF
                        self.save_config()
                        self._log_message(f"[DISCOVERY] Node added: {name}", is_system_log=True)
                        self.root.after(0, self._render_nodes)

                self._log_message("[DISCOVERY] Scan complete.", is_system_log=True)

            except Exception as e:
                self._log_message(f"[DISCOVERY] Error: {str(e)}", is_system_log=True)

    def _generate_name(self, url):
        if "chat.mistral.ai" in url: return "Mistral"
        if "chat.z.ai" in url: return "GLM"
        if "qwenlm.ai" in url: return "Qwen"
        if "perplexity.ai" in url: return "Perplexity"
        if "suno.com" in url: return "Suno"
        if "kimi.com" in url: return "Kimi"
        try:
            domain = url.split("//")[1].split("/")[0]
            parts = domain.split(".")
            return parts[0].capitalize() if len(parts) >= 2 else domain.capitalize()
        except Exception:
            return "Unknown"

    async def _check_rate_limit(self, page, node_name):
        try:
            return await page.evaluate("""() => {
                const selectors = ['div[class*="banner"]', 'div[class*="notification"]', 'div[role="alert"]'];
                const keywords = ["Free limit reached", "upgrade to SuperGrok", "Try again later", "reached your limit", "rate limit", "timeout", "session expired"];
                for (let s of selectors) {
                    for (let el of document.querySelectorAll(s)) {
                        if (el.offsetWidth === 0 && el.offsetHeight === 0) continue;
                        const text = el.innerText || "";
                        for (let kw of keywords) {
                            if (text.includes(kw)) return true;
                        }
                    }
                }
                return false;
            }""")
        except Exception:
            return False

    async def _detect_selectors(self, page):
        try:
            input_candidates = [
                "textarea", "[contenteditable='true']", "div[role='textbox']",
                "rich-textarea", "p.is-empty[data-placeholder]", "input[type='text']",
                "div[class*='input']", "div[class*='chat-input']", "div[class*='prompt']",
                "div[class*='composer']"
            ]
            input_sel = None
            for sel in input_candidates:
                try:
                    elem = await page.query_selector(sel)
                    if elem and await elem.is_visible():
                        test = f"MMRC_TEST_{random.randint(1000,9999)}"
                        await page.fill(sel, test)
                        content = await page.input_value(sel)
                        if test in content:
                            input_sel = sel
                            await page.fill(sel, "")
                            self._log_message(f"[DETECT] Input: {sel}", is_system_log=True)
                            break
                except Exception:
                    continue

            if not input_sel:
                try:
                    editable = await page.query_selector("[contenteditable='true']")
                    if editable:
                        input_sel = "[contenteditable='true']"
                    else:
                        input_sel = "body"
                    self._log_message(f"[DETECT] Fallback input: {input_sel}", is_system_log=True)
                except Exception:
                    pass

            output_candidates = [
                "[class*='message']", "[data-role='assistant']", "article",
                "div.assistant", "model-response", ".model-response-text",
                "div.markdown", "[class*='response']", "[class*='chat']"
            ]
            output_sel = None
            for sel in output_candidates:
                try:
                    if await page.query_selector(sel):
                        output_sel = sel
                        self._log_message(f"[DETECT] Output: {sel}", is_system_log=True)
                        break
                except Exception:
                    continue

            return input_sel, output_sel
        except Exception as e:
            self._log_message(f"[DETECT] Error: {str(e)}", is_system_log=True)
            return None, None

    # ==============================================================
    # CORE: TOGGLE & HANDSHAKE
    # ==============================================================

    def _on_toggle(self, node_name):
        """Toggle a node ON or OFF. Triggers handshake if turning ON."""
        data = self.nodes[node_name]

        if data["var"].get():
            # Turning ON
            self._log_message(f"[TOGGLE] {node_name} ON. Starting handshake.", is_system_log=True)
            self.node_state[node_name] = NodeState.TOGGLED
            self.stacks[node_name].clear()
            self.stacks[node_name].append(MMRC_HANDSHAKE)
            self._render_nodes()
            self.save_config()

            # Run handshake in background
            threading.Thread(
                target=lambda: asyncio.run(self._handshake_cycle(node_name)),
                daemon=True
            ).start()
        else:
            # Turning OFF
            self._log_message(f"[TOGGLE] {node_name} OFF.", is_system_log=True)
            self.node_state[node_name] = NodeState.OFF
            self.stacks[node_name].clear()
            self._render_nodes()
            self._update_relay_button()
            self.save_config()

    async def _handshake_cycle(self, node_name):
        """Send handshake and wait for response."""
        self._log_message(f"[HANDSHAKE] Sending to {node_name}...", is_system_log=True)

        try:
            async with async_playwright() as p:
                browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
                context = browser.contexts[0]

                # Log all pages for debugging
                self._log_message(f"[HANDSHAKE] Looking for {node_name}...", is_system_log=True)
                for p_candidate in context.pages:
                    self._log_message(f"  - {p_candidate.url}", is_system_log=True)

                # Find the page using flexible domain matching
                page = None
                domain = self.nodes[node_name]["domain"]
                for p_candidate in context.pages:
                    if domain in p_candidate.url:
                        page = p_candidate
                        self._log_message(f"[HANDSHAKE] Found {node_name} at: {p_candidate.url}", is_system_log=True)
                        break

                if not page:
                    self._log_message(f"[HANDSHAKE] {node_name} offline. Domain '{domain}' not found in any open page.", is_system_log=True)
                    self.node_state[node_name] = NodeState.FAILED
                    self.nodes[node_name]["var"].set(False)
                    self.root.after(0, self._render_nodes)
                    self.root.after(0, self._update_relay_button)
                    return

                await page.bring_to_front()

                # Get or detect selectors
                if "input_selector" not in self.nodes[node_name]:
                    input_sel, output_sel = await self._detect_selectors(page)
                    if input_sel and output_sel:
                        self.nodes[node_name]["input_selector"] = input_sel
                        self.nodes[node_name]["output_selector"] = output_sel
                        self.save_config()
                        self._log_message(f"[HANDSHAKE] Detected selectors for {node_name}", is_system_log=True)
                    else:
                        self._log_message(f"[HANDSHAKE] Could not detect selectors for {node_name}", is_system_log=True)
                        self.node_state[node_name] = NodeState.FAILED
                        self.nodes[node_name]["var"].set(False)
                        self.root.after(0, self._render_nodes)
                        self.root.after(0, self._update_relay_button)
                        return

                selector = self.nodes[node_name].get("input_selector", "body")
                payload = MMRC_HANDSHAKE

                # Clear and fill
                await self._clear_input(page, selector)
                await self._fill_input(page, payload, selector)

                # Submit
                await self._submit(page)

                self.node_state[node_name] = NodeState.HANDSHAKING
                self.root.after(0, self._render_nodes)

                # Wait for response (15s timeout)
                responded = await self._wait_for_response(page, node_name, timeout=15)

                if responded:
                    raw = await self._get_response(page, node_name)
                    clean, dropped = self._parse_response(raw)
                    if clean and not dropped:
                        self.node_state[node_name] = NodeState.HANDSHAKED
                        self._log_message(f"[HANDSHAKE] {node_name} handshake SUCCESS!", is_system_log=True)
                    else:
                        self.node_state[node_name] = NodeState.FAILED
                        self._log_message(f"[HANDSHAKE] {node_name} handshake FAILED.", is_system_log=True)
                        self.nodes[node_name]["var"].set(False)
                else:
                    self.node_state[node_name] = NodeState.FAILED
                    self._log_message(f"[HANDSHAKE] {node_name} handshake TIMEOUT.", is_system_log=True)
                    self.nodes[node_name]["var"].set(False)

                self.root.after(0, self._render_nodes)
                self.root.after(0, self._update_relay_button)
                self.root.after(0, self.save_config)

        except Exception as e:
            self._log_message(f"[HANDSHAKE] Error: {str(e)}", is_system_log=True)
            self.node_state[node_name] = NodeState.FAILED
            self.nodes[node_name]["var"].set(False)
            self.root.after(0, self._render_nodes)
            self.root.after(0, self._update_relay_button)

    # ==============================================================
    # CORE: RELAY
    # ==============================================================

    def _start_relay(self):
        if self.relay_state != RelayState.IDLE:
            self._log_message("[RELAY] Already running.", is_system_log=True)
            return

        raw_msg = self.text_input.get("1.0", tk.END).strip()
        if not raw_msg:
            return

        active_names = [
            name for name in self.nodes
            if self.node_state.get(name) == NodeState.HANDSHAKED
        ]
        if not active_names:
            self._log_message("[RELAY] No handshaked nodes.", is_system_log=True)
            return

        self.relay_state = RelayState.FILLING
        self.relay_btn.config(state=tk.DISABLED)
        self.text_input.delete("1.0", tk.END)
        self.log_box.delete("1.0", tk.END)

        payload = f"🎩 Cozmo - {raw_msg}"
        self._log_message(f"\n{payload}\n{'='*50}", is_system_log=False)

        # Add to all active stacks
        for name in active_names:
            self.stacks[name].append(payload)

        threading.Thread(
            target=lambda: asyncio.run(self._relay_cycle(active_names)),
            daemon=True
        ).start()

    async def _relay_cycle(self, active_names):
        """Main relay loop."""
        try:
            async with async_playwright() as p:
                browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
                context = browser.contexts[0]

                for name in active_names:
                    if self.node_state.get(name) != NodeState.HANDSHAKED:
                        continue

                    if not self.stacks[name]:
                        continue

                    page = None
                    domain = self.nodes[name]["domain"]
                    for p_candidate in context.pages:
                        if domain in p_candidate.url:
                            page = p_candidate
                            break

                    if not page:
                        self._log_message(f"[RELAY] {name} offline.", is_system_log=True)
                        continue

                    await page.bring_to_front()

                    # Ensure selectors
                    if "input_selector" not in self.nodes[name]:
                        input_sel, output_sel = await self._detect_selectors(page)
                        if input_sel and output_sel:
                            self.nodes[name]["input_selector"] = input_sel
                            self.nodes[name]["output_selector"] = output_sel
                            self.save_config()
                        else:
                            self._log_message(f"[RELAY] No selectors for {name}.", is_system_log=True)
                            continue

                    # Build payload from stack
                    payload = ""
                    while self.stacks[name]:
                        payload += self.stacks[name].popleft() + "\n\n"
                    payload = payload.strip()

                    if not payload:
                        continue

                    selector = self.nodes[name].get("input_selector", "body")

                    # Clear, fill, submit
                    await self._clear_input(page, selector)
                    await self._fill_input(page, payload, selector)
                    await self._submit(page)

                    self._log_message(f"[RELAY] Sent to {name}. Awaiting response...", is_system_log=True)

                    # Wait for response (45s)
                    responded = await self._wait_for_response(page, name, timeout=45)

                    if responded:
                        raw = await self._get_response(page, name)
                        clean, dropped = self._parse_response(raw)

                        if dropped:
                            self._log_message(f"[RELAY] {name} dropped out.", is_system_log=True)
                            self.node_state[name] = NodeState.OFF
                            self.nodes[name]["var"].set(False)
                            self.root.after(0, self._render_nodes)
                            self.root.after(0, self._update_relay_button)
                            self.root.after(0, self.save_config)
                            continue

                        if clean:
                            relay = f"{self.nodes[name]['icon']} {name} - {clean}"
                            self._log_message(f"\n{relay}\n", is_system_log=False)

                            # Broadcast to all other active nodes
                            for recipient in active_names:
                                if recipient != name and self.node_state.get(recipient) == NodeState.HANDSHAKED:
                                    self.stacks[recipient].append(relay)
                    else:
                        self._log_message(f"[RELAY] {name} response timeout.", is_system_log=True)

                self._log_message("[RELAY] Cycle complete.", is_system_log=True)

        except Exception as e:
            self._log_message(f"[RELAY] Error: {str(e)}", is_system_log=True)
        finally:
            self.relay_state = RelayState.IDLE
            self.root.after(0, lambda: self.relay_btn.config(state=tk.NORMAL))
            self.root.after(0, self._update_relay_button)
            self.root.after(0, self._render_nodes)

    # ==============================================================
    # DOM HELPERS
    # ==============================================================

    async def _clear_input(self, page, selector):
        """Clear input field thoroughly."""
        try:
            is_contenteditable = False
            if selector and selector != "fallback":
                try:
                    is_contenteditable = await page.evaluate(f"""
                        const el = document.querySelector('{selector}');
                        return el ? el.getAttribute('contenteditable') === 'true' : false;
                    """)
                except Exception:
                    pass

            if is_contenteditable:
                await page.evaluate(f"""
                    const el = document.querySelector('{selector}');
                    if (el) {{
                        el.innerHTML = '';
                        el.innerText = '';
                        el.textContent = '';
                    }}
                """)
                self._log_message("[CLEAR] Contenteditable cleared.", is_system_log=True)
                return

            if selector and selector != "fallback":
                await page.fill(selector, "")
                await page.focus(selector)
                await page.keyboard.press("Control+A")
                await page.keyboard.press("Backspace")
                await page.keyboard.press("Delete")
                self._log_message("[CLEAR] Input cleared.", is_system_log=True)
            else:
                await page.click("body")
                await page.keyboard.press("Control+A")
                await page.keyboard.press("Backspace")
                self._log_message("[CLEAR] Fallback clear.", is_system_log=True)
        except Exception as e:
            self._log_message(f"[CLEAR] Error: {str(e)}", is_system_log=True)

    async def _fill_input(self, page, text, selector):
        """Fill input field with text."""
        try:
            if selector and selector != "fallback":
                await page.click(selector)
            else:
                await page.click("body")
                editable = await page.query_selector("[contenteditable='true']")
                if editable:
                    await editable.click()

            await asyncio.sleep(0.2)
            await page.keyboard.type(text)
            self._log_message("[FILL] Typed payload.", is_system_log=True)
        except Exception as e:
            self._log_message(f"[FILL] Error: {str(e)}", is_system_log=True)

    async def _submit(self, page):
        """Submit using Send button + Enter."""
        try:
            send_selectors = [
                'button[aria-label*="Send"]',
                'button[aria-label*="send"]',
                'button[type="submit"]',
                'button:has-text("Send")',
                'button:has-text("send")',
                'button[class*="send"]',
                'button[class*="submit"]',
                'div[role="button"][aria-label*="Send"]',
                '[data-testid="send-button"]'
            ]
            clicked = False
            for sel in send_selectors:
                try:
                    btn = await page.query_selector(sel)
                    if btn and await btn.is_visible():
                        await btn.click()
                        self._log_message("[SUBMIT] Clicked Send button.", is_system_log=True)
                        clicked = True
                        break
                except Exception:
                    continue

            await page.keyboard.press("Enter")
            self._log_message("[SUBMIT] Pressed Enter.", is_system_log=True)

            if not clicked:
                self._log_message("[SUBMIT] No Send button; Enter only.", is_system_log=True)
        except Exception as e:
            self._log_message(f"[SUBMIT] Error: {str(e)}", is_system_log=True)

    async def _wait_for_response(self, page, node_name, timeout=45):
        """Wait for response with timeout."""
        last_len = 0
        stable = 0
        max_turns = min(timeout, 45)
        start_time = asyncio.get_event_loop().time()

        for _ in range(max_turns):
            await asyncio.sleep(1.0)

            if asyncio.get_event_loop().time() - start_time > timeout:
                return False

            is_active = await page.evaluate("""() => {
                const stop = document.querySelector('button[aria-label*="Stop"], button[aria-label*="Cancel"], .stop-icon');
                const stream = document.querySelector('div[data-is-streaming="true"], .streaming, [class*="typing"]');
                const loader = document.querySelector('div.animate-spin, div.loading, div.spinner, div.dots');
                return !!(stop || stream || loader);
            }""")

            current = await self._get_response(page, node_name)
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

    async def _get_response(self, page, node_name):
        """Get latest response with fallback selectors."""
        data = self.nodes[node_name]
        selector = data.get("output_selector")

        if not selector or selector == "fallback":
            fallbacks = [
                "[class*='message']", "[data-role='assistant']", "article",
                "div.assistant", "model-response", ".model-response-text",
                "div.markdown", "[class*='response']", "[class*='chat']"
            ]
            for sel in fallbacks:
                try:
                    elems = await page.query_selector_all(sel)
                    for elem in reversed(elems):
                        text = await elem.inner_text()
                        if text and "🟩" in text and "🔚" in text:
                            if "CRITICAL PROTOCOL RULES" not in text and "<end of MMRC handshake>" not in text:
                                return self._filter_system_prompt(text.strip())
                except Exception:
                    continue
            return "No response text extracted from DOM."

        try:
            elems = await page.query_selector_all(selector)
            for elem in reversed(elems):
                text = await elem.inner_text()
                if text and "🟩" in text and "🔚" in text:
                    if "CRITICAL PROTOCOL RULES" not in text and "<end of MMRC handshake>" not in text:
                        return self._filter_system_prompt(text.strip())

            # Fallback chain
            fallbacks = [
                "[class*='message']", "[data-role='assistant']", "article",
                "div.assistant", "model-response", ".model-response-text",
                "div.markdown", "[class*='response']"
            ]
            for sel in fallbacks:
                try:
                    elems = await page.query_selector_all(sel)
                    for elem in reversed(elems):
                        text = await elem.inner_text()
                        if text and "🟩" in text and "🔚" in text:
                            if "CRITICAL PROTOCOL RULES" not in text and "<end of MMRC handshake>" not in text:
                                return self._filter_system_prompt(text.strip())
                except Exception:
                    continue
            return "No response text extracted from DOM."
        except Exception as e:
            self._log_message(f"[RESPONSE] Error: {str(e)}", is_system_log=True)
            return "No response text extracted from DOM."

    def _filter_system_prompt(self, text):
        if "CRITICAL PROTOCOL RULES" in text or "<end of MMRC handshake>" in text:
            start = text.find("🟩")
            return text[start:] if start != -1 else ""
        return text

    def _parse_response(self, text):
        trimmed = text.strip()
        dropped_out = False

        if "🟩" in trimmed and "🔚" in trimmed:
            start = trimmed.find("🟩")
            end = trimmed.find("🔚", start)
            if end != -1:
                if "🛑" in trimmed[end:]:
                    dropped_out = True
                return trimmed[start+1:end].strip(), dropped_out
        return trimmed, dropped_out

# ==============================================================
# ENTRY POINT
# ==============================================================

if __name__ == "__main__":
    root = tk.Tk()
    app = MMRCBridge(root)
    root.mainloop()