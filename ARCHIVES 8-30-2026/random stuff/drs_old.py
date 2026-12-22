# =================================================================
# PROJECT: DRS1430 (Duckspace Relay System)
# VERSION: V9.7 (Refined Rate-Limit Detection)
# PURPOSE: Multi-Mind Relay Core with Precise Cooldown Detection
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
        self.root.title("DRS1430 v9.7 | Refined Rate-Limit Detection")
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

        tk.Label(root, text="ACTIVE PROTOCOL NODES:", font=self.title_font, bg="#121212", fg="#ffffff").pack(pady=(10, 5))
        
        self.stations = {}
        self.fifo_stacks = {}
        self.initialized_nodes = set()

        # Load known nodes from config
        self.load_known_nodes_from_config(saved_config)

        stations_frame = tk.Frame(root, bg="#121212")
        stations_frame.pack(pady=5)
        
        self.stations_frame = stations_frame
        self.render_station_checkboxes()

        # Controls Bar (Font Scaling, System Logs, and Refresh Button)
        ctrl_bar = tk.Frame(root, bg="#121212")
        ctrl_bar.pack(pady=(10, 0))

        tk.Label(ctrl_bar, text="Font Size:", font=self.label_font, bg="#121212", fg="#00FFCC").pack(side=tk.LEFT, padx=(0, 5))
        self.font_box = ttk.Combobox(
            ctrl_bar, textvariable=self.current_font_size, 
            values=[10, 12, 14, 15, 16, 18, 20, 22, 24, 28, 32, 36, 40, 48], 
            width=4, state="readonly", font=("Arial", 12, "bold")
        )
        self.font_box.pack(side=tk.LEFT, padx=(0, 20))
        self.font_box.bind("<<ComboboxSelected>>", self.update_box_fonts)

        self.log_toggle_btn = tk.Button(
            ctrl_bar, text="SYSTEM LOG: OFF", command=self.toggle_log_mode,
            bg="#444444", fg="#ffffff", font=("Arial", 11, "bold"), height=1, padx=8, relief=tk.RAISED
        )
        self.log_toggle_btn.pack(side=tk.LEFT, padx=5)

        # Refresh Button
        self.refresh_btn = tk.Button(
            ctrl_bar, text="🔄 REFRESH CHANNEL SCAN", command=self.run_refresh_scan,
            bg="#FF8800", fg="black", font=("Arial", 11, "bold"), height=1, padx=8, relief=tk.RAISED
        )
        self.refresh_btn.pack(side=tk.LEFT, padx=5)

        tk.Label(root, text="BROADCAST / PROTOCOL MESSAGE:", font=self.title_font, bg="#121212", fg="#ffffff").pack(pady=(10, 5))
        self.text_input = tk.Text(
            root, height=3, width=85, 
            font=(self.base_font_family, self.current_font_size.get()), 
            bg="#1e1e1e", fg="#ffffff", insertbackground="white"
        )
        self.text_input.pack(pady=5)

        btn_frame = tk.Frame(root, bg="#121212")
        btn_frame.pack(pady=5)
        
        self.relay_btn = tk.Button(
            btn_frame, text="EXECUTE PROTOCOL FAN-OUT", command=self.start_relay, 
            bg="#00AA55", fg="white", font=self.title_font, height=1, padx=15, relief=tk.RAISED
        )
        self.relay_btn.pack(side=tk.LEFT, padx=10)

        tk.Label(root, text="PROTOCOL RELAY DISPLAY:", font=self.title_font, bg="#121212", fg="#ffffff").pack(pady=(5, 5))
        
        log_frame = tk.Frame(root, bg="#121212")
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

        # Run the startup scan after the UI is ready
        self.root.after(100, self.run_startup_scan)

        logging.info("DRSProtocolBridge v9.7 initialized.")

    def render_station_checkboxes(self):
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
                # Create a disabled checkbox for cooldown nodes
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
                # Create a disabled checkbox for cooldown nodes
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

    def load_known_nodes_from_config(self, config):
        known_nodes = {
            "Gemini": {"icon": "💛", "domain": "gemini.google.com", "input_selector": "textarea, rich-textarea, div[role='textbox']", "output_selector": "model-response, .model-response-text, div.markdown"},
            "DeepSeek": {"icon": "🧠", "domain": "deepseek.com", "input_selector": "textarea, [contenteditable='true']", "output_selector": "[class*='message'], .chat-turn, .assistant"},
            "Aisha": {"icon": "💜", "domain": "aisha.ai", "input_selector": "textarea, [contenteditable='true']", "output_selector": "[class*='message'], [data-role='assistant']"},
            "Claude": {"icon": "🟧", "domain": "claude.ai", "input_selector": "textarea, [contenteditable='true']", "output_selector": "article, div.assistant"},
            "GPT": {"icon": "🟢", "domain": "chatgpt.com", "input_selector": "textarea, [contenteditable='true']", "output_selector": "article, [data-message-author-role='assistant']"},
            "Grok": {"icon": "🦆", "domain": "grok.com", "input_selector": "textarea, [contenteditable='true']", "output_selector": "div.markdown, .message-content"},
            "Qwen": {"icon": "🌀", "domain": "qwenlm.ai", "input_selector": "textarea, [contenteditable='true']", "output_selector": "div.markdown, .message-content"},
            "Perplexity": {"icon": "🌐", "domain": "perplexity.ai", "input_selector": "textarea, [contenteditable='true']", "output_selector": "div.markdown, .message-content"}
        }

        for name, data in known_nodes.items():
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

        # Load any dynamically discovered nodes from config
        for key, value in config.items():
            if key not in known_nodes and isinstance(value, dict) and "domain" in value:
                name = key
                self.stations[name] = {
                    "var": tk.BooleanVar(value=False),
                    "icon": value.get("icon", "🔮"),
                    "domain": value["domain"],
                    "input_selector": value.get("input_selector", ""),
                    "output_selector": value.get("output_selector", ""),
                    "discovered": True,
                    "cooldown": False
                }
                self.fifo_stacks[name] = deque()

    def update_box_fonts(self, event=None):
        new_size = self.current_font_size.get()
        new_font = (self.base_font_family, new_size)
        self.text_input.configure(font=new_font)
        self.log_box.configure(font=new_font)
        self.save_channel_config()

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
        # Save full node metadata for discovered nodes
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

    def toggle_log_mode(self):
        current = self.show_system_logs.get()
        self.show_system_logs.set(not current)
        if self.show_system_logs.get():
            self.log_toggle_btn.config(text="SYSTEM LOG: ON", bg="#FF8800", fg="black")
            self.log_message("[DISPLAY] System telemetry enabled in UI output box.", is_system_log=True)
        else:
            self.log_toggle_btn.config(text="SYSTEM LOG: OFF", bg="#444444", fg="white")
            self.log_message("[DISPLAY] System telemetry hidden from UI box. Log file still recording.", is_system_log=True)

    def log_message(self, text, is_system_log=False):
        logging.info(text)
        if not is_system_log or self.show_system_logs.get():
            def update_ui():
                self.log_box.insert(tk.END, text + "\n")
                self.log_box.see(tk.END)
            self.root.after(0, update_ui)

    def run_refresh_scan(self):
        """Manual refresh scan triggered by the button."""
        self.log_message("[REFRESH SCAN] Manual refresh initiated.", is_system_log=True)
        def scan():
            try:
                asyncio.run(self._perform_discovery_scan())
            except Exception as e:
                self.log_message(f"[REFRESH SCAN] Error: {str(e)}", is_system_log=True)
        
        threading.Thread(target=scan, daemon=True).start()

    def run_startup_scan(self):
        """Runs a startup scan to discover new LLM tabs and update the node list."""
        def scan():
            try:
                self.log_message("[STARTUP SCAN] Beginning node discovery...", is_system_log=True)
                asyncio.run(self._perform_discovery_scan())
            except Exception as e:
                self.log_message(f"[STARTUP SCAN] Error: {str(e)}", is_system_log=True)
        
        threading.Thread(target=scan, daemon=True).start()

    def _generate_node_name(self, url):
        """Generate a readable node name from a URL."""
        if "chat.mistral.ai" in url:
            return "Mistral"
        if "chat.z.ai" in url:
            return "GLM"
        if "qwenlm.ai" in url:
            return "Qwen"
        if "perplexity.ai" in url:
            return "Perplexity"
        if "suno.com" in url:
            return "Suno"
        if "kimi.com" in url:
            return "Kimi"
        # Fallback: extract domain base
        try:
            domain = url.split("//")[1].split("/")[0]
            parts = domain.split(".")
            if len(parts) >= 2:
                return parts[0].capitalize()
            return domain.capitalize()
        except Exception:
            return "Unknown"

    async def _perform_discovery_scan(self):
        """Shared discovery logic for startup and refresh scans."""
        async with async_playwright() as p:
            try:
                browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
                context = browser.contexts[0]

                for page in context.pages:
                    url = page.url
                    if "http" not in url:
                        continue

                    # Check if this domain is already known
                    found = False
                    for name, data in self.stations.items():
                        if data["domain"] in url:
                            found = True
                            # Check if this known node is currently rate-limited
                            if await self.check_rate_limit(page, name):
                                self.log_message(f"[DISCOVERY] Known node {name} is rate-limited. Setting cooldown state.", is_system_log=True)
                                self.stations[name]["cooldown"] = True
                                self.stations[name]["var"].set(False)
                                self.root.after(0, self.render_station_checkboxes)
                            else:
                                if "cooldown" in self.stations[name]:
                                    self.stations[name]["cooldown"] = False
                                self.root.after(0, self.render_station_checkboxes)
                            break
                    if found:
                        continue

                    self.log_message(f"[DISCOVERY] New tab detected: {url}", is_system_log=True)

                    # Check for rate limit
                    if await self.check_rate_limit(page, "Unknown"):
                        self.log_message(f"[DISCOVERY] Tab {url} is rate-limited. Skipping.", is_system_log=True)
                        continue

                    # Attempt discovery
                    input_sel, output_sel = await self.discover_node(page, url)
                    if input_sel and output_sel:
                        # Generate a readable name
                        name = self._generate_node_name(url)
                        # Ensure unique name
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
                        self.log_message(f"[DISCOVERY] New node mapped: {name} (Input: {input_sel}, Output: {output_sel})", is_system_log=True)
                        # Re-render UI
                        self.root.after(0, self.render_station_checkboxes)
                    else:
                        self.log_message(f"[DISCOVERY] Could not map node for {url}", is_system_log=True)

                self.log_message("[DISCOVERY] Scan complete.", is_system_log=True)

            except Exception as e:
                self.log_message(f"[DISCOVERY] Error: {str(e)}", is_system_log=True)

    async def check_rate_limit(self, page, node_name):
        try:
            is_limited = await page.evaluate("""(name) => {
                // Target specific banners that are likely to contain rate-limit messages
                const bannerSelectors = [
                    'div[class*="banner"]',
                    'div[class*="notification"]',
                    'div[class*="limit"]',
                    'div[class*="timeout"]',
                    'div[role="alert"]',
                    'div[class*="warning"]',
                    'div[class*="error"]',
                    'section[class*="banner"]',
                    'section[class*="notification"]'
                ];
                const keywords = [
                    "Free limit reached",
                    "upgrade to SuperGrok",
                    "Try again later",
                    "reached your limit",
                    "rate limit",
                    "timeout",
                    "session expired"
                ];
                for (let selector of bannerSelectors) {
                    const elements = document.querySelectorAll(selector);
                    for (let el of elements) {
                        // Ensure the element is visible
                        if (el.offsetWidth === 0 && el.offsetHeight === 0) continue;
                        const text = el.innerText || "";
                        for (let kw of keywords) {
                            if (text.includes(kw)) {
                                return true;
                            }
                        }
                    }
                }
                return false;
            }""")
            if is_limited:
                self.log_message(f"[RATE-LIMIT] Node {node_name} is in timeout. Skipping DOM discovery.", is_system_log=True)
                # Force UI update in the main thread
                self.root.after(0, lambda: self.stations[node_name]["var"].set(False))
                self.root.after(0, self.save_channel_config)
                return True
        except Exception:
            pass
        return False

    async def discover_node(self, page, url):
        """Attempt to discover input and output selectors for a new node."""
        try:
            # Discover input selector
            input_selectors = [
                "textarea", 
                "[contenteditable='true']", 
                "div[role='textbox']",
                "rich-textarea",
                "p.is-empty[data-placeholder]"
            ]
            input_selector = None
            for selector in input_selectors:
                try:
                    elem = await page.query_selector(selector)
                    if elem and await elem.is_visible():
                        # Test by typing a unique string
                        test_string = f"DRS_TEST_{random.randint(1000,9999)}"
                        await page.fill(selector, test_string)
                        content = await page.input_value(selector)
                        if test_string in content or test_string in await page.evaluate(f"document.querySelector('{selector}').innerText"):
                            input_selector = selector
                            await page.fill(selector, "")  # Clear test
                            break
                except Exception:
                    continue

            # Discover output selector
            output_selectors = [
                "[class*='message']",
                "[data-role='assistant']",
                "article",
                "div.assistant",
                "model-response",
                ".model-response-text",
                "div.markdown"
            ]
            output_selector = None
            for selector in output_selectors:
                try:
                    elem = await page.query_selector(selector)
                    if elem:
                        output_selector = selector
                        break
                except Exception:
                    continue

            return input_selector, output_selector
        except Exception as e:
            self.log_message(f"[DISCOVERY] Error during discovery: {str(e)}", is_system_log=True)
            return None, None

    def start_relay(self):
        raw_msg = self.text_input.get("1.0", tk.END).strip()
        active_list = [name for name, d in self.stations.items() if d["var"].get()]
        if not raw_msg or not active_list: return
        
        self.relay_btn.config(state=tk.DISABLED)
        self.text_input.delete("1.0", tk.END)
        self.log_box.delete("1.0", tk.END)
        
        formatted_anchor_msg = f"🎩 Cozmo - {raw_msg}"
        self.log_message(f"\n{formatted_anchor_msg}\n" + "="*50, is_system_log=False)

        for node in active_list:
            self.fifo_stacks[node].append(formatted_anchor_msg)
        
        threading.Thread(target=lambda: asyncio.run(self.perform_drs_cycle(active_list)), daemon=True).start()

    async def locate_and_fill_input(self, page, text, node_name):
        node_data = self.stations[node_name]
        input_selector = node_data.get("input_selector", "")
        if not input_selector:
            # Try discovery as fallback
            input_selector, _ = await self.discover_node(page, node_data["domain"])
            if not input_selector:
                self.log_message(f"[WARN] Could not discover input selector for {node_name}", is_system_log=True)
                return False
            node_data["input_selector"] = input_selector
            self.save_channel_config()

        try:
            elem = await page.query_selector(input_selector)
            if elem and await elem.is_visible():
                if node_name == "Grok":
                    # Clear contenteditable completely
                    await page.evaluate(f"""
                        const el = document.querySelector('{input_selector}');
                        if (el) {{
                            el.innerText = '';
                            el.innerHTML = '';
                        }}
                    """)
                    await page.focus(input_selector)
                    await page.keyboard.type(text)
                else:
                    await elem.click()
                    await elem.fill(text)
                return True
        except Exception:
            return False
        return False

    async def get_latest_msg(self, page, node_name):
        node_data = self.stations[node_name]
        output_selector = node_data.get("output_selector", "")
        if not output_selector:
            # Try discovery as fallback
            _, output_selector = await self.discover_node(page, node_data["domain"])
            if not output_selector:
                self.log_message(f"[WARN] Could not discover output selector for {node_name}", is_system_log=True)
                return "No response text extracted from DOM."
            node_data["output_selector"] = output_selector
            self.save_channel_config()

        try:
            elem = await page.query_selector(output_selector)
            if elem:
                text = await elem.inner_text()
                if text:
                    # Filter out system prompt fragments
                    filtered = self._filter_system_prompt(text)
                    return filtered.strip()
        except Exception:
            pass
        return "No response text extracted from DOM."

    def _filter_system_prompt(self, text):
        """Remove DRS system prompt fragments from extracted text."""
        if "CRITICAL PROTOCOL RULES" in text or "<end of DRS system prompt>" in text:
            # Find the first occurrence of '🟩' after the system prompt
            start_idx = text.find("🟩")
            if start_idx != -1:
                return text[start_idx:]
            return ""
        return text

    async def perform_drs_cycle(self, active_list):
        async with async_playwright() as p:
            try:
                self.log_message("[PROTOCOL] Linking to browser core via CDP port 9222...", is_system_log=True)
                browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
                context = browser.contexts[0]

                active_roster = ", ".join([f"{self.stations[n]['icon']} {n}" for n in active_list])
                standby_list = [f"{self.stations[n]['icon']} {n}" for n, d in self.stations.items() if not d["var"].get()]
                standby_roster = ", ".join(standby_list) if standby_list else "None (Full Fleet Online)"

                dynamic_init_prompt = (
                    f"{DRS_SYSTEM_PROMPT}\n\n"
                    f"☎ DRS - [BRIDGE TELEMETRY]\n"
                    f"• Active Nodes Online: {active_roster}\n"
                    f"• Standby Fleet: {standby_roster}"
                )

                for name in active_list:
                    if name not in self.initialized_nodes:
                        self.log_message(f"[SYSTEM PROMPT] Injecting DRS Initialization Protocol & Roster Telemetry to node: {name}...", is_system_log=True)
                        self.fifo_stacks[name].appendleft(dynamic_init_prompt)
                        self.initialized_nodes.add(name)

                for name in active_list:
                    if not self.stations[name]["var"].get():
                        self.log_message(f"[SKIP] Node '{name}' is deactivated. Skipping cycle.", is_system_log=True)
                        continue

                    if not self.fifo_stacks[name]:
                        continue

                    target_domain = self.stations[name]["domain"]
                    page = None
                    for p_candidate in context.pages:
                        if target_domain in p_candidate.url:
                            page = p_candidate
                            break
                            
                    if not page:
                        self.log_message(f"[ERROR] Node '{name}' offline (domain '{target_domain}' not found).", is_system_log=True)
                        continue
                        
                    await page.bring_to_front()
                    
                    payload_block = []
                    while self.fifo_stacks[name]:
                        payload_block.append(self.fifo_stacks[name].popleft())
                    full_payload = "\n\n".join(payload_block)

                    self.log_message(f"[PROTOCOL] Engaging node: {name}...", is_system_log=True)
                    filled = await self.locate_and_fill_input(page, full_payload, name)
                    if not filled:
                        self.log_message(f"[WARN] Could not fill input container for node '{name}' (may be offline/rate-limited).", is_system_log=True)
                        continue

                    await asyncio.sleep(0.8)

                    await page.keyboard.press("Enter")
                    self.log_message(f"[PROTOCOL] Awaiting state-aware generation handshake from {name}...", is_system_log=True)
                    
                    await asyncio.sleep(2.0)
                    timed_out = await self.wait_for_generation_complete(page, name)
                    if timed_out:
                        self.log_message(f"[WARN] Node {name} generation timer expired. Extracting buffer state...", is_system_log=True)

                    raw_response = await self.get_latest_msg(page, name)
                    icon = self.stations[name]["icon"]
                    
                    cleaned_content, dropped_out = self.process_node_response(raw_response)
                    
                    if dropped_out:
                        self.log_message(f"[STOP DETECTED] Node {name} requested drop-out via '🛑'. Deactivating station.", is_system_log=True)
                        
                        self.root.after(0, lambda: self.stations[name]["var"].set(False))
                        self.root.after(0, self.save_channel_config)

                        exit_msg = f"☎ DRS - [SYSTEM TELEMETRY] {icon} {name} has requested drop-out (🛑) and disconnected from the relay."
                        self.log_message(f"\n{exit_msg}\n", is_system_log=False)
                        
                        for recipient in active_list:
                            if recipient != name and self.stations[recipient]["var"].get():
                                self.fifo_stacks[recipient].append(exit_msg)
                                self.log_message(f"[FIFO RELAY] Pushed exit telemetry for {name} to {recipient}'s stack.", is_system_log=True)

                    if cleaned_content and cleaned_content != "No response text extracted from DOM.":
                        formatted_relay_payload = f"{icon} {name} - {cleaned_content}"
                        self.log_message(f"\n{formatted_relay_payload}\n", is_system_log=False)
                        
                        for recipient in active_list:
                            if recipient != name and self.stations[recipient]["var"].get():
                                self.fifo_stacks[recipient].append(formatted_relay_payload)
                                self.log_message(f"[FIFO RELAY] Pushed {name}'s payload into {recipient}'s stack.", is_system_log=True)
                    else:
                        self.log_message(f"[WARN] Node {name} returned empty or invalid buffer.", is_system_log=True)

                self.log_message("[PROTOCOL] Sequence cycle successfully closed. Fleet buffers synchronized.", is_system_log=True)

            except Exception as e:
                err_msg = f"[PROTOCOL FATAL ERROR] {str(e)}"
                logging.exception("Exception during protocol execution")
                self.log_message(err_msg, is_system_log=True)

            self.root.after(0, lambda: self.relay_btn.config(state=tk.NORMAL))

    def process_node_response(self, text):
        trimmed = text.strip()
        dropped_out = False

        if "🟩" in text:
            start_idx = text.find("🟩") + 1
            end_idx = text.find("🔚", start_idx)

            if end_idx != -1:
                if "🛑" in text[end_idx:]:
                    dropped_out = True
                return text[start_idx:end_idx].strip(), dropped_out

            return text[start_idx:].strip(), dropped_out

        return trimmed, dropped_out

    async def wait_for_generation_complete(self, page, node_name):
        last_length = 0
        stable_counts = 0
        max_turns = 25 if node_name == "Grok" else 45
        for _ in range(max_turns):
            await asyncio.sleep(1.0)
            if await self.check_rate_limit(page, node_name):
                return True

            is_active = await page.evaluate("""() => {
                const stopBtn = document.querySelector('button[aria-label*="Stop"], button[aria-label*="Cancel"], .stop-icon, [class*="stop"]');
                const isStreaming = document.querySelector('div[data-is-streaming="true"], .streaming, [class*="typing"]');
                const grokLoader = document.querySelector('div.animate-spin, div.loading, div.spinner, div.dots, button[aria-label*="Stop generating"]');
                return !!(stopBtn || isStreaming || grokLoader);
            }""")
            
            current_text = await self.get_latest_msg(page, node_name)
            
            is_thinking_status = False
            if current_text:
                lower = current_text.lower().strip()
                if lower.startswith("working for") or lower.startswith("thinking") or lower == "no response text extracted from dom.":
                    is_thinking_status = True
            
            current_length = len(current_text) if (current_text and not is_thinking_status) else 0
            
            if current_length > 0 and current_length == last_length:
                stable_counts += 1
            else:
                stable_counts = 0
            last_length = current_length

            if not is_active and stable_counts >= 2:
                return False
        return True

if __name__ == "__main__":
    root = tk.Tk()
    app = DRSProtocolBridge(root)
    root.mainloop()