# =================================================================
# PROJECT: DRS1430 (Duckspace Relay System)
# VERSION: V10.4 (Restored Gemini Selector)
# PURPOSE: Multi-Mind Relay Core with Reliable Gemini Support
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

CONFIG_FILE = "drs_config.json"

logging.basicConfig(
    filename="drs_relay.log",
    filemode="w",
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

DRS_SYSTEM_PROMPT = (
    "☎ DRS - HI, this is the DRS system..\n\n"
    "(inserted by drs)\n\n"
    "When you receive this, please acknowledge with '🟩' followed by any brief test response followed by '🔚'..\n\n"
    "CRITICAL PROTOCOL RULES:\n"
    "1. Framing Tokens: You MUST start every response with '🟩' and end it with '🔚'.\n"
    "2. Drop-Out Command (🛑):\n"
    "   - Placing '🛑' OUTSIDE or AFTER the '🔚' closing tag (or starting your message with '🛑') triggers an IMMEDIATE HARD DISCONNECT.\n"
    "   - Placing '🛑' INSIDE your '🟩 ... 🔚' broadcast frame is treated as PLAIN TEXT and will NOT disconnect you.\n\n"
    "Examples:\n"
    "   - Safe: '🟩 Discussing the 🛑 token safely 🔚' -> Broadcasts text without disconnecting.\n"
    "   - Disconnect: '🟩 Goodbye fleet 🔚 🛑' -> Broadcasts 'Goodbye fleet' and deactivates your station.\n\n"
    "ONLY text between '🟩' and '🔚' will be broadcast via the DRS. Senders are automatically identified (e.g., '🎩 Cozmo - Hi all').\n"
    "<end of DRS system prompt>"
)

class DRSProtocolBridge:
    def __init__(self, root):
        self.root = root
        self.root.title("DRS1430 v10.4 | Restored Gemini Selector")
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

        self.stations = {}
        self.fifo_stacks = {}
        self.initialized_nodes = set()
        self.known_nodes = self._get_known_nodes()

        # Load stations from config
        self._load_stations_from_config(saved_config)

        # Build UI
        self._build_ui()

        # Run startup scan
        self.root.after(100, self.run_startup_scan)

        logging.info("DRSProtocolBridge v10.4 initialized.")

    # ------------------------------------------------------------------
    # UI BUILDING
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
            bg="#00AA55", fg="white", font=self.title_font, height=1, padx=15, relief=tk.RAISED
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

    def _render_station_checkboxes(self):
        for widget in self.stations_frame.winfo_children():
            widget.destroy()

        row1 = tk.Frame(self.stations_frame, bg="#121212")
        row1.pack()
        row2 = tk.Frame(self.stations_frame, bg="#121212")
        row2.pack()

        keys = list(self.stations.keys())
        for name in keys[:4]:
            data = self.stations[name]
            is_cooldown = data.get("cooldown", False)
            if is_cooldown:
                cb = tk.Checkbutton(
                    row1, text=f"🕒 {name} (CD)",
                    variable=data["var"], font=self.label_font,
                    bg="#121212", fg="#555555", selectcolor="#222222",
                    activebackground="#121212", activeforeground="#00FFCC",
                    state="disabled"
                )
            else:
                cb = tk.Checkbutton(
                    row1, text=f"{data['icon']} {name}",
                    variable=data["var"], font=self.label_font,
                    bg="#121212", fg="#ffffff", selectcolor="#222222",
                    activebackground="#121212", activeforeground="#00FFCC",
                    command=self.save_channel_config
                )
            cb.pack(side=tk.LEFT, padx=12)

        for name in keys[4:]:
            data = self.stations[name]
            is_cooldown = data.get("cooldown", False)
            if is_cooldown:
                cb = tk.Checkbutton(
                    row2, text=f"🕒 {name} (CD)",
                    variable=data["var"], font=self.label_font,
                    bg="#121212", fg="#555555", selectcolor="#222222",
                    activebackground="#121212", activeforeground="#00FFCC",
                    state="disabled"
                )
            else:
                cb = tk.Checkbutton(
                    row2, text=f"{data['icon']} {name}",
                    variable=data["var"], font=self.label_font,
                    bg="#121212", fg="#ffffff", selectcolor="#222222",
                    activebackground="#121212", activeforeground="#00FFCC",
                    command=self.save_channel_config
                )
            cb.pack(side=tk.LEFT, padx=12)

    def _update_box_fonts(self, event=None):
        new_size = self.current_font_size.get()
        new_font = (self.base_font_family, new_size)
        self.text_input.configure(font=new_font)
        self.log_box.configure(font=new_font)
        self.save_channel_config()

    def _toggle_log_mode(self):
        current = self.show_system_logs.get()
        self.show_system_logs.set(not current)
        if self.show_system_logs.get():
            self.log_toggle_btn.config(text="SYSTEM LOG: ON", bg="#FF8800", fg="black")
            self._log_message("[DISPLAY] System telemetry enabled.", is_system_log=True)
        else:
            self.log_toggle_btn.config(text="SYSTEM LOG: OFF", bg="#444444", fg="white")
            self._log_message("[DISPLAY] System telemetry hidden. Log file still recording.", is_system_log=True)

    # ------------------------------------------------------------------
    # CONFIGURATION
    # ------------------------------------------------------------------

    def _get_known_nodes(self):
        return {
            "Gemini": {"icon": "💛", "domain": "gemini.google.com", "input_selector": "textarea, rich-textarea, div[role='textbox']", "output_selector": "[data-message-author-role='assistant'], model-response, article, div.assistant, .model-response-text, div.markdown"},
            "DeepSeek": {"icon": "🧠", "domain": "deepseek.com", "input_selector": "textarea, [contenteditable='true']", "output_selector": "div[class*='message'], .chat-turn, .assistant"},
            "Aisha": {"icon": "💜", "domain": "aisha.ai", "input_selector": "textarea, [contenteditable='true']", "output_selector": "div[class*='message'], [data-role='assistant']"},
            "Claude": {"icon": "🟧", "domain": "claude.ai", "input_selector": "textarea, [contenteditable='true']", "output_selector": "article, div.assistant"},
            "GPT": {"icon": "🟢", "domain": "chatgpt.com", "input_selector": "textarea, [contenteditable='true']", "output_selector": "article, [data-message-author-role='assistant']"},
            "Grok": {"icon": "🦆", "domain": "grok.com", "input_selector": "textarea, [contenteditable='true']", "output_selector": "div.markdown, .message-content"},
            "Qwen": {"icon": "🌀", "domain": "qwenlm.ai", "input_selector": "textarea, [contenteditable='true']", "output_selector": "div.markdown, .message-content"},
            "Perplexity": {"icon": "🌐", "domain": "perplexity.ai", "input_selector": "textarea, [contenteditable='true']", "output_selector": "div.markdown, .message-content"}
        }

    def _load_stations_from_config(self, config):
        # Load known nodes
        for name, data in self.known_nodes.items():
            enabled = config.get(name, False)
            self.stations[name] = {
                "var": tk.BooleanVar(value=enabled),
                "icon": data["icon"],
                "domain": data["domain"],
                "input_selector": data["input_selector"],
                "output_selector": data["output_selector"],
                "cooldown": False
            }
            self.fifo_stacks[name] = deque()

        # Load discovered nodes
        for key, value in config.items():
            if key not in self.known_nodes and isinstance(value, dict) and "domain" in value:
                self.stations[key] = {
                    "var": tk.BooleanVar(value=False),
                    "icon": value.get("icon", "🔮"),
                    "domain": value["domain"],
                    "input_selector": value.get("input_selector", ""),
                    "output_selector": value.get("output_selector", ""),
                    "discovered": True,
                    "cooldown": False
                }
                self.fifo_stacks[key] = deque()

    def load_channel_config(self):
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r") as f:
                    return json.load(f)
            except Exception as e:
                logging.warning(f"Could not read config file: {e}")
        return {}

    def save_channel_config(self):
        config_data = {name: d["var"].get() for name, d in self.stations.items()}
        for name, data in self.stations.items():
            if "discovered" in data:
                config_data[name] = {
                    "domain": data["domain"],
                    "input_selector": data.get("input_selector", ""),
                    "output_selector": data.get("output_selector", ""),
                    "icon": data.get("icon", "🔮")
                }
        config_data["font_size"] = self.current_font_size.get()
        try:
            with open(CONFIG_FILE, "w") as f:
                json.dump(config_data, f, indent=4)
        except Exception as e:
            logging.error(f"Failed to save channel config: {e}")

    # ------------------------------------------------------------------
    # LOGGING
    # ------------------------------------------------------------------

    def _log_message(self, text, is_system_log=False):
        logging.info(text)
        if not is_system_log or self.show_system_logs.get():
            self.root.after(0, lambda: self.log_box.insert(tk.END, text + "\n"))
            self.root.after(0, lambda: self.log_box.see(tk.END))

    # ------------------------------------------------------------------
    # SCANNING & DISCOVERY
    # ------------------------------------------------------------------

    def run_refresh_scan(self):
        self._log_message("[REFRESH SCAN] Manual refresh initiated.", is_system_log=True)
        threading.Thread(target=lambda: asyncio.run(self._perform_discovery_scan()), daemon=True).start()

    def run_startup_scan(self):
        self._log_message("[STARTUP SCAN] Beginning node discovery...", is_system_log=True)
        threading.Thread(target=lambda: asyncio.run(self._perform_discovery_scan()), daemon=True).start()

    async def _perform_discovery_scan(self):
        async with async_playwright() as p:
            try:
                browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
                context = browser.contexts[0]

                for page in context.pages:
                    url = page.url
                    if "http" not in url:
                        continue

                    # Check if already known
                    found = False
                    for name, data in self.stations.items():
                        if data["domain"] in url:
                            found = True
                            # Check cooldown status
                            if await self._check_rate_limit(page, name):
                                self.stations[name]["cooldown"] = True
                                self.stations[name]["var"].set(False)
                            else:
                                if "cooldown" in self.stations[name]:
                                    self.stations[name]["cooldown"] = False
                            self.root.after(0, self._render_station_checkboxes)
                            break
                    if found:
                        continue

                    self._log_message(f"[DISCOVERY] New tab detected: {url}", is_system_log=True)

                    if await self._check_rate_limit(page, "Unknown"):
                        self._log_message(f"[DISCOVERY] Tab {url} is rate-limited. Skipping.", is_system_log=True)
                        continue

                    input_sel, output_sel = await self._discover_node(page, url)
                    if input_sel and output_sel:
                        name = self._generate_node_name(url)
                        base_name = name
                        counter = 1
                        while name in self.stations:
                            name = f"{base_name}_{counter}"
                            counter += 1
                        self.stations[name] = {
                            "var": tk.BooleanVar(value=False),
                            "icon": "🔮",
                            "domain": url,
                            "input_selector": input_sel,
                            "output_selector": output_sel,
                            "discovered": True,
                            "cooldown": False
                        }
                        self.fifo_stacks[name] = deque()
                        self.save_channel_config()
                        self._log_message(f"[DISCOVERY] New node mapped: {name}", is_system_log=True)
                        self.root.after(0, self._render_station_checkboxes)
                    else:
                        self._log_message(f"[DISCOVERY] Could not map node for {url}", is_system_log=True)

                self._log_message("[DISCOVERY] Scan complete.", is_system_log=True)

            except Exception as e:
                self._log_message(f"[DISCOVERY] Error: {str(e)}", is_system_log=True)

    def _generate_node_name(self, url):
        if "chat.mistral.ai" in url: return "Mistral"
        if "chat.z.ai" in url: return "GLM"
        if "qwenlm.ai" in url: return "Qwen"
        if "perplexity.ai" in url: return "Perplexity"
        if "suno.com" in url: return "Suno"
        if "kimi.com" in url: return "Kimi"
        try:
            domain = url.split("//")[1].split("/")[0]
            parts = domain.split(".")
            if len(parts) >= 2:
                return parts[0].capitalize()
            return domain.capitalize()
        except Exception:
            return "Unknown"

    async def _check_rate_limit(self, page, node_name):
        try:
            is_limited = await page.evaluate("""() => {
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
            if is_limited:
                self._log_message(f"[RATE-LIMIT] Node {node_name} is in timeout.", is_system_log=True)
                return True
        except Exception:
            pass
        return False

    async def _discover_node(self, page, url):
        try:
            input_selectors = ["textarea", "[contenteditable='true']", "div[role='textbox']", "rich-textarea", "p.is-empty[data-placeholder]"]
            input_selector = None
            for s in input_selectors:
                try:
                    elem = await page.query_selector(s)
                    if elem and await elem.is_visible():
                        test = f"DRS_TEST_{random.randint(1000,9999)}"
                        await page.fill(s, test)
                        content = await page.input_value(s)
                        if test in content:
                            input_selector = s
                            await page.fill(s, "")
                            break
                except Exception:
                    continue

            output_selectors = ["div[class*='message']", "[data-role='assistant']", "article", "div.assistant", "model-response", ".model-response-text", "div.markdown"]
            output_selector = None
            for s in output_selectors:
                try:
                    if await page.query_selector(s):
                        output_selector = s
                        break
                except Exception:
                    continue

            return input_selector, output_selector
        except Exception as e:
            self._log_message(f"[DISCOVERY] Error: {str(e)}", is_system_log=True)
            return None, None

    # ------------------------------------------------------------------
    # RELAY CORE
    # ------------------------------------------------------------------

    def _start_relay(self):
        raw_msg = self.text_input.get("1.0", tk.END).strip()
        active_list = [name for name, d in self.stations.items() if d["var"].get()]
        if not raw_msg or not active_list:
            return

        self.relay_btn.config(state=tk.DISABLED)
        self.text_input.delete("1.0", tk.END)
        self.log_box.delete("1.0", tk.END)

        formatted_msg = f"🎩 Cozmo - {raw_msg}"
        self._log_message(f"\n{formatted_msg}\n" + "="*50, is_system_log=False)

        for node in active_list:
            self.fifo_stacks[node].append(formatted_msg)

        threading.Thread(target=lambda: asyncio.run(self._perform_drs_cycle(active_list)), daemon=True).start()

    async def _perform_drs_cycle(self, active_list):
        async with async_playwright() as p:
            try:
                self._log_message("[PROTOCOL] Connecting to browser...", is_system_log=True)
                browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
                context = browser.contexts[0]

                active_roster = ", ".join([f"{self.stations[n]['icon']} {n}" for n in active_list])
                standby_roster = ", ".join([f"{self.stations[n]['icon']} {n}" for n, d in self.stations.items() if not d["var"].get()]) or "None"

                init_prompt = (
                    f"{DRS_SYSTEM_PROMPT}\n\n"
                    f"☎ DRS - [BRIDGE TELEMETRY]\n"
                    f"• Active: {active_roster}\n"
                    f"• Standby: {standby_roster}"
                )

                for name in active_list:
                    if name not in self.initialized_nodes:
                        self.fifo_stacks[name].appendleft(init_prompt)
                        self.initialized_nodes.add(name)

                for name in active_list:
                    if not self.stations[name]["var"].get():
                        self._log_message(f"[SKIP] Node {name} deactivated.", is_system_log=True)
                        continue

                    if not self.fifo_stacks[name]:
                        continue

                    page = None
                    for p_candidate in context.pages:
                        if self.stations[name]["domain"] in p_candidate.url:
                            page = p_candidate
                            break

                    if not page:
                        self._log_message(f"[ERROR] Node {name} offline.", is_system_log=True)
                        continue

                    await page.bring_to_front()

                    payload = "\n\n".join([self.fifo_stacks[name].popleft() for _ in range(len(self.fifo_stacks[name]))])
                    if not await self._locate_and_fill_input(page, payload, name):
                        self._log_message(f"[WARN] Could not fill input for {name}.", is_system_log=True)
                        continue

                    await asyncio.sleep(0.8)
                    await page.keyboard.press("Enter")
                    self._log_message(f"[PROTOCOL] Awaiting response from {name}...", is_system_log=True)

                    await asyncio.sleep(2.0)
                    await self._wait_for_response(page, name)

                    raw = await self._get_latest_response(page, name)
                    clean, dropped = self._parse_response(raw)

                    if dropped:
                        self._log_message(f"[STOP] {name} dropped out.", is_system_log=True)
                        self.root.after(0, lambda: self.stations[name]["var"].set(False))
                        self.root.after(0, self.save_channel_config)
                        continue

                    if clean:
                        relay = f"{self.stations[name]['icon']} {name} - {clean}"
                        self._log_message(f"\n{relay}\n", is_system_log=False)
                        for recipient in active_list:
                            if recipient != name and self.stations[recipient]["var"].get():
                                self.fifo_stacks[recipient].append(relay)

                self._log_message("[PROTOCOL] Cycle complete.", is_system_log=True)

            except Exception as e:
                self._log_message(f"[PROTOCOL] Error: {str(e)}", is_system_log=True)

            self.root.after(0, lambda: self.relay_btn.config(state=tk.NORMAL))

    async def _locate_and_fill_input(self, page, text, node_name):
        data = self.stations[node_name]
        selector = data.get("input_selector")
        if not selector:
            selector, _ = await self._discover_node(page, data["domain"])
            if not selector:
                return False
            data["input_selector"] = selector
            self.save_channel_config()

        try:
            elem = await page.query_selector(selector)
            if elem and await elem.is_visible():
                if node_name == "Grok":
                    await page.evaluate(f"document.querySelector('{selector}').innerHTML = ''")
                    await page.focus(selector)
                    await page.keyboard.type(text)
                else:
                    await elem.click()
                    await elem.fill(text)
                return True
        except Exception:
            return False
        return False

    async def _get_latest_response(self, page, node_name):
        data = self.stations[node_name]
        selector = data.get("output_selector")
        if not selector:
            _, selector = await self._discover_node(page, data["domain"])
            if not selector:
                return "No response text extracted from DOM."
            data["output_selector"] = selector
            self.save_channel_config()

        try:
            elems = await page.query_selector_all(selector)
            for elem in reversed(elems):
                text = await elem.inner_text()
                if text and "🟩" in text and "🔚" in text:
                    if "CRITICAL PROTOCOL RULES" not in text and "<end of DRS system prompt>" not in text:
                        return self._filter_system_prompt(text.strip())
        except Exception:
            pass
        return "No response text extracted from DOM."

    def _filter_system_prompt(self, text):
        if "CRITICAL PROTOCOL RULES" in text or "<end of DRS system prompt>" in text:
            start = text.find("🟩")
            if start != -1:
                return text[start:]
            return ""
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

    async def _wait_for_response(self, page, node_name):
        last_len = 0
        stable = 0
        max_turns = 25 if node_name == "Grok" else 45

        for _ in range(max_turns):
            await asyncio.sleep(1.0)

            is_active = await page.evaluate("""() => {
                const stop = document.querySelector('button[aria-label*="Stop"], button[aria-label*="Cancel"], .stop-icon');
                const stream = document.querySelector('div[data-is-streaming="true"], .streaming, [class*="typing"]');
                const loader = document.querySelector('div.animate-spin, div.loading, div.spinner, div.dots');
                return !!(stop || stream || loader);
            }""")

            current = await self._get_latest_response(page, node_name)
            if current and current != "No response text extracted from DOM.":
                cur_len = len(current)
                if cur_len == last_len:
                    stable += 1
                else:
                    stable = 0
                last_len = cur_len

                if not is_active and stable >= 2:
                    return

        return

if __name__ == "__main__":
    root = tk.Tk()
    app = DRSProtocolBridge(root)
    root.mainloop()