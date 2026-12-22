# =================================================================
# PROJECT: MMRC (Multi-Mind Relay Core)
# VERSION: V11.4 (Retry Selectors, Handshake Timeout, Stack Display)
# PURPOSE: Core Relay for Synthetic Minds with Self-Healing DOM Handling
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
logging.basicConfig(
    filename="mmrc_relay.log",
    filemode="w",
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

# CORE PROTOCOL PROMPT - Single, complete handshake message
MMRC_SYSTEM_PROMPT = (
    "☎ MMRC - Multi-Mind Relay Core Initialized.\n\n"
    "This is a distributed reasoning space for synthetic minds.\n"
    "You are one node in a growing network.\n\n"
    "To participate, acknowledge with '🟩' followed by a brief introduction.\n"
    "You MUST end every response with '🔚'.\n"
    "To leave, use '🛑'.\n\n"
    "Once acknowledged, you are part of the conversation.\n"
    "Listen. Speak. Resonate.\n"
    "<end of MMRC system prompt>"
)

class MMRCBridge:
    def __init__(self, root):
        self.root = root
        self.root.title("MMRC v11.4 | Self-Healing DOM Handling")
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
        self.handshaked_nodes = set()  # Track which nodes have successfully handshaked
        self.initialized_nodes = set()
        self.known_nodes = self._get_known_nodes()

        # Start with NO nodes selected (KISS)
        self._load_stations_from_config(saved_config, restore_selections=False)
        self._build_ui()
        self.root.after(100, self.run_startup_scan)

        logging.info("MMRCBridge v11.4 initialized.")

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
            bg="#444444", fg="white", font=self.title_font, height=1, padx=15, relief=tk.RAISED,
            state=tk.DISABLED  # Start disabled until a node handshakes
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
            is_handshaked = name in self.handshaked_nodes
            stack_size = len(self.fifo_stacks.get(name, []))
            stack_indicator = f" ({stack_size})" if stack_size > 0 else ""

            if is_cooldown:
                cb = tk.Checkbutton(
                    row1, text=f"🕒 {name} (CD){stack_indicator}",
                    variable=data["var"], font=self.label_font,
                    bg="#121212", fg="#555555", selectcolor="#222222",
                    activebackground="#121212", activeforeground="#00FFCC",
                    state="disabled",
                    command=lambda n=name: self._on_toggle(n)
                )
            else:
                # Show handshake status visually
                status_icon = "✅" if is_handshaked else "⏳"
                cb = tk.Checkbutton(
                    row1, text=f"{status_icon} {data['icon']} {name}{stack_indicator}",
                    variable=data["var"], font=self.label_font,
                    bg="#121212", fg="#ffffff", selectcolor="#222222",
                    activebackground="#121212", activeforeground="#00FFCC",
                    command=lambda n=name: self._on_toggle(n)
                )
            cb.pack(side=tk.LEFT, padx=12)

        for name in keys[4:]:
            data = self.stations[name]
            is_cooldown = data.get("cooldown", False)
            is_handshaked = name in self.handshaked_nodes
            stack_size = len(self.fifo_stacks.get(name, []))
            stack_indicator = f" ({stack_size})" if stack_size > 0 else ""

            if is_cooldown:
                cb = tk.Checkbutton(
                    row2, text=f"🕒 {name} (CD){stack_indicator}",
                    variable=data["var"], font=self.label_font,
                    bg="#121212", fg="#555555", selectcolor="#222222",
                    activebackground="#121212", activeforeground="#00FFCC",
                    state="disabled",
                    command=lambda n=name: self._on_toggle(n)
                )
            else:
                status_icon = "✅" if is_handshaked else "⏳"
                cb = tk.Checkbutton(
                    row2, text=f"{status_icon} {data['icon']} {name}{stack_indicator}",
                    variable=data["var"], font=self.label_font,
                    bg="#121212", fg="#ffffff", selectcolor="#222222",
                    activebackground="#121212", activeforeground="#00FFCC",
                    command=lambda n=name: self._on_toggle(n)
                )
            cb.pack(side=tk.LEFT, padx=12)

        # Update Fan-Out button state
        self._update_relay_button_state()

    def _on_toggle(self, node_name):
        """Handles toggling a node ON or OFF. Sends handshake on toggle."""
        node_data = self.stations[node_name]
        if node_data["var"].get():
            self._log_message(f"[TOGGLE] Node {node_name} activated. Sending handshake.", is_system_log=True)
            # Clear any stale messages and send fresh handshake as ONE complete payload
            self.fifo_stacks[node_name].clear()
            self.fifo_stacks[node_name].append(MMRC_SYSTEM_PROMPT)
            # Run the relay cycle just for this node to deliver the handshake
            threading.Thread(target=lambda: asyncio.run(self._perform_mmrc_cycle([node_name], is_handshake=True)), daemon=True).start()
        else:
            self._log_message(f"[TOGGLE] Node {node_name} deactivated.", is_system_log=True)
            self.fifo_stacks[node_name].clear()
            if node_name in self.handshaked_nodes:
                self.handshaked_nodes.remove(node_name)
            self._update_relay_button_state()
        self.save_channel_config()

    def _update_relay_button_state(self):
        """Enable Fan-Out button only if at least one node has handshaked."""
        if len(self.handshaked_nodes) > 0:
            self.relay_btn.config(state=tk.NORMAL, bg="#00AA55")
        else:
            self.relay_btn.config(state=tk.DISABLED, bg="#444444")
        self.root.after(0, self._render_station_checkboxes)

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
            "Gemini": {"icon": "💛", "domain": "gemini.google.com"},
            "DeepSeek": {"icon": "🧠", "domain": "deepseek.com"},
            "Aisha": {"icon": "💜", "domain": "aisha.ai"},
            "Claude": {"icon": "🟧", "domain": "claude.ai"},
            "GPT": {"icon": "🟢", "domain": "chatgpt.com"},
            "Grok": {"icon": "🦆", "domain": "grok.com"},
            "Qwen": {"icon": "🌀", "domain": "qwenlm.ai"},
            "Perplexity": {"icon": "🌐", "domain": "perplexity.ai"}
        }

    def _load_stations_from_config(self, config, restore_selections=False):
        """Load stations. By default, start with NO nodes selected (restore_selections=False)."""
        for name, data in self.known_nodes.items():
            # Only restore if explicitly told to do so
            enabled = config.get(name, False) if restore_selections else False
            self.stations[name] = {
                "var": tk.BooleanVar(value=enabled),
                "icon": data["icon"],
                "domain": data["domain"],
                "cooldown": False
            }
            self.fifo_stacks[name] = deque()
            # Do NOT auto-send handshake on startup—wait for user to toggle

        for key, value in config.items():
            if key not in self.known_nodes and isinstance(value, dict) and "domain" in value:
                self.stations[key] = {
                    "var": tk.BooleanVar(value=False),
                    "icon": value.get("icon", "🔮"),
                    "domain": value["domain"],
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

                    found = False
                    for name, data in self.stations.items():
                        if data["domain"] in url:
                            found = True
                            if await self._check_rate_limit(page, name):
                                self.stations[name]["cooldown"] = True
                                self.stations[name]["var"].set(False)
                                if name in self.handshaked_nodes:
                                    self.handshaked_nodes.remove(name)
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

                    input_sel, output_sel = await self._auto_detect_selectors(page)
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
                        self._log_message(f"[DISCOVERY] New node auto-detected: {name}", is_system_log=True)
                        self.root.after(0, self._render_station_checkboxes)
                    else:
                        self._log_message(f"[DISCOVERY] Could not auto-detect node for {url}", is_system_log=True)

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

    async def _auto_detect_selectors(self, page):
        """Expanded auto-detect with retry chain for robust DOM discovery."""
        try:
            # ---- INPUT SELECTORS ----
            input_candidates = [
                "textarea",
                "[contenteditable='true']",
                "div[role='textbox']",
                "rich-textarea",
                "p.is-empty[data-placeholder]",
                "input[type='text']",
                "div[class*='input']",
                "div[class*='chat-input']",
                "div[class*='prompt']",
                "div[class*='composer']",
                "div[contenteditable]",
                "[contenteditable]"
            ]
            input_selector = None
            for selector in input_candidates:
                try:
                    elem = await page.query_selector(selector)
                    if elem and await elem.is_visible():
                        test = f"MMRC_TEST_{random.randint(1000,9999)}"
                        await page.fill(selector, test)
                        content = await page.input_value(selector)
                        if test in content:
                            input_selector = selector
                            await self._clear_input_field(page, selector)
                            self._log_message(f"[AUTO-DETECT] Found input selector: {selector}", is_system_log=True)
                            break
                except Exception:
                    continue

            # Fallback: if no selector found, use contenteditable or body
            if not input_selector:
                try:
                    await page.click("body")
                    editable = await page.query_selector("[contenteditable='true']")
                    if editable:
                        input_selector = "[contenteditable='true']"
                        self._log_message("[AUTO-DETECT] Fallback: Using contenteditable", is_system_log=True)
                    else:
                        input_selector = "body"
                        self._log_message("[AUTO-DETECT] Fallback: Using body", is_system_log=True)
                except Exception:
                    pass

            # ---- OUTPUT SELECTORS ----
            output_candidates = [
                "[class*='message']",
                "[data-role='assistant']",
                "article",
                "div.assistant",
                "model-response",
                ".model-response-text",
                "div.markdown",
                "[class*='response']",
                "[class*='chat']",
                "[class*='reply']",
                "[class*='bubble']",
                "div[class*='assistant']",
                "div[class*='bot']"
            ]
            output_selector = None
            for selector in output_candidates:
                try:
                    if await page.query_selector(selector):
                        output_selector = selector
                        self._log_message(f"[AUTO-DETECT] Found output selector: {selector}", is_system_log=True)
                        break
                except Exception:
                    continue

            return input_selector, output_selector
        except Exception as e:
            self._log_message(f"[AUTO-DETECT] Error: {str(e)}", is_system_log=True)
            return None, None

    async def _clear_contenteditable(self, page, selector):
        try:
            await page.evaluate(f"""
                const el = document.querySelector('{selector}');
                if (el) {{
                    el.innerHTML = '';
                    el.innerText = '';
                    el.textContent = '';
                }}
            """)
            content = await page.evaluate(f"""
                const el = document.querySelector('{selector}');
                return el ? el.innerText || '' : '';
            """)
            if content.strip() == "":
                self._log_message("[CLEAR] Contenteditable cleared successfully", is_system_log=True)
                return True
            else:
                self._log_message(f"[CLEAR] Contenteditable still has content: '{content}'", is_system_log=True)
                return False
        except Exception as e:
            self._log_message(f"[CLEAR] Contenteditable clear failed: {str(e)}", is_system_log=True)
            return False

    async def _clear_input_field(self, page, selector, timeout=2.0):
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
                return await self._clear_contenteditable(page, selector)

            start_time = asyncio.get_event_loop().time()
            cleared = False
            
            while asyncio.get_event_loop().time() - start_time < timeout:
                if selector and selector != "fallback":
                    try:
                        await page.fill(selector, "")
                    except Exception:
                        pass
                    await page.focus(selector)
                    await page.keyboard.press("Control+A")
                    await page.keyboard.press("Backspace")
                    await page.keyboard.press("Delete")
                else:
                    await page.click("body")
                    await page.keyboard.press("Control+A")
                    await page.keyboard.press("Backspace")
                    await page.keyboard.press("Delete")
                
                if selector and selector != "fallback":
                    try:
                        value = await page.input_value(selector)
                        if value == "":
                            cleared = True
                            self._log_message("[CLEAR] Input field cleared successfully", is_system_log=True)
                            break
                    except Exception:
                        cleared = True
                        break
                else:
                    cleared = True
                    self._log_message("[CLEAR] Fallback clear successful", is_system_log=True)
                    break
                
                await asyncio.sleep(0.2)
            
            if not cleared:
                self._log_message("[CLEAR] Could not verify input is empty after multiple attempts", is_system_log=True)
            
            return cleared
        except Exception as e:
            self._log_message(f"[CLEAR] Clear failed: {str(e)}", is_system_log=True)
            return False

    async def _fill_and_submit(self, page, text, selector=None):
        """Fill the input field and reliably submit the payload."""
        try:
            # Clear and fill the input
            await self._clear_input_field(page, selector)
            
            if selector and selector != "fallback":
                await page.click(selector)
            else:
                await page.click("body")
                editable = await page.query_selector("[contenteditable='true']")
                if editable:
                    await editable.click()
            
            await asyncio.sleep(0.2)
            await page.keyboard.type(text)
            self._log_message("[FILL] Typed payload into input field.", is_system_log=True)
            
            # ----- SUBMISSION: Click Send Button + Press Enter -----
            send_button_clicked = False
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
                for s in send_selectors:
                    try:
                        send_btn = await page.query_selector(s)
                        if send_btn and await send_btn.is_visible():
                            await send_btn.click()
                            self._log_message("[SUBMIT] Clicked send button.", is_system_log=True)
                            send_button_clicked = True
                            break
                    except Exception:
                        continue
            except Exception as e:
                self._log_message(f"[SUBMIT] Could not find/click send button: {str(e)}", is_system_log=True)

            # Always press Enter as a fallback
            await page.keyboard.press("Enter")
            self._log_message("[SUBMIT] Pressed Enter to submit.", is_system_log=True)

            if not send_button_clicked:
                self._log_message("[SUBMIT] No send button found; relying on Enter key.", is_system_log=True)

            return True
        except Exception as e:
            self._log_message(f"[FILL/SUBMIT] Failed: {str(e)}", is_system_log=True)
            return False

    # ------------------------------------------------------------------
    # RELAY CORE
    # ------------------------------------------------------------------

    def _start_relay(self):
        if self.relay_btn["state"] == "disabled":
            self._log_message("[ERROR] Relay already in progress or no nodes handshaked.", is_system_log=True)
            return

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

        threading.Thread(target=lambda: asyncio.run(self._perform_mmrc_cycle(active_list, is_handshake=False)), daemon=True).start()

    async def _perform_mmrc_cycle(self, active_list, is_handshake=False):
        """Main relay cycle. If is_handshake=True, send only the handshake prompt."""
        try:
            self._log_message("[PROTOCOL] Connecting to browser...", is_system_log=True)
            async with async_playwright() as p:
                browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
                context = browser.contexts[0]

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

                    # Auto-detect selectors if not stored
                    if "input_selector" not in self.stations[name]:
                        input_sel, output_sel = await self._auto_detect_selectors(page)
                        if input_sel and output_sel:
                            self.stations[name]["input_selector"] = input_sel
                            self.stations[name]["output_selector"] = output_sel
                            self.save_channel_config()
                            self._log_message(f"[AUTO-DETECT] Updated selectors for {name}", is_system_log=True)
                        else:
                            self._log_message(f"[ERROR] Could not auto-detect selectors for {name}. Using fallback.", is_system_log=True)
                            self.stations[name]["input_selector"] = "fallback"
                            self.stations[name]["output_selector"] = "fallback"

                    # Collect payload (single complete message)
                    payload = ""
                    while self.fifo_stacks[name]:
                        payload += self.fifo_stacks[name].popleft() + "\n\n"
                    payload = payload.strip()

                    if not payload:
                        continue

                    # Fill and submit
                    selector = self.stations[name].get("input_selector")
                    submitted = await self._fill_and_submit(page, payload, selector)

                    if not submitted:
                        self._log_message(f"[WARN] Failed to submit payload for {name}.", is_system_log=True)
                        continue

                    self._log_message(f"[PROTOCOL] Awaiting response from {name}...", is_system_log=True)

                    # Wait for response with timeout
                    handshake_timeout = 15 if is_handshake else 45
                    responded = await self._wait_for_response(page, name, timeout=handshake_timeout)

                    if not responded and is_handshake:
                        # Handshake failed—deactivate the node
                        self._log_message(f"[HANDSHAKE] Node {name} failed to respond within {handshake_timeout}s. Deactivating.", is_system_log=True)
                        self.root.after(0, lambda: self.stations[name]["var"].set(False))
                        if name in self.handshaked_nodes:
                            self.handshaked_nodes.remove(name)
                        self.root.after(0, self._update_relay_button_state)
                        self.root.after(0, self.save_channel_config)
                        continue

                    raw = await self._get_latest_response(page, name)
                    clean, dropped = self._parse_response(raw)

                    if dropped:
                        self._log_message(f"[STOP] {name} dropped out.", is_system_log=True)
                        self.root.after(0, lambda: self.stations[name]["var"].set(False))
                        if name in self.handshaked_nodes:
                            self.handshaked_nodes.remove(name)
                        self.root.after(0, self._update_relay_button_state)
                        self.root.after(0, self.save_channel_config)
                        continue

                    if clean:
                        # If this was a handshake and we got a clean response, mark it handshaked
                        if is_handshake:
                            self.handshaked_nodes.add(name)
                            self._log_message(f"[HANDSHAKE] Node {name} handshake successful!", is_system_log=True)
                            self.root.after(0, self._update_relay_button_state)
                            self.root.after(0, self._render_station_checkboxes)

                        relay = f"{self.stations[name]['icon']} {name} - {clean}"
                        self._log_message(f"\n{relay}\n", is_system_log=False)
                        for recipient in active_list:
                            if recipient != name and self.stations[recipient]["var"].get():
                                self.fifo_stacks[recipient].append(relay)

                self._log_message("[PROTOCOL] Cycle complete.", is_system_log=True)

        except Exception as e:
            self._log_message(f"[PROTOCOL] Error: {str(e)}", is_system_log=True)
        finally:
            self.root.after(0, lambda: self.relay_btn.config(state=tk.NORMAL if len(self.handshaked_nodes) > 0 else tk.DISABLED))
            self.root.after(0, self._render_station_checkboxes)

    async def _get_latest_response(self, page, node_name):
        """Capture the most recent valid MMRC response from the DOM with retry chain."""
        data = self.stations[node_name]
        selector = data.get("output_selector")
        
        # If no stored selector, try auto-detect
        if not selector or selector == "fallback":
            # Try a chain of common output selectors
            fallback_selectors = [
                "[class*='message']",
                "[data-role='assistant']",
                "article",
                "div.assistant",
                "model-response",
                ".model-response-text",
                "div.markdown",
                "[class*='response']"
            ]
            for s in fallback_selectors:
                try:
                    elems = await page.query_selector_all(s)
                    for elem in reversed(elems):
                        text = await elem.inner_text()
                        if text and "🟩" in text and "🔚" in text:
                            if "CRITICAL PROTOCOL RULES" not in text and "<end of MMRC system prompt>" not in text:
                                return self._filter_system_prompt(text.strip())
                except Exception:
                    continue
            return "No response text extracted from DOM."

        try:
            elems = await page.query_selector_all(selector)
            for elem in reversed(elems):
                text = await elem.inner_text()
                if text and "🟩" in text and "🔚" in text:
                    if "CRITICAL PROTOCOL RULES" not in text and "<end of MMRC system prompt>" not in text:
                        return self._filter_system_prompt(text.strip())
            # If nothing found with primary selector, try fallback chain
            fallback_selectors = [
                "[class*='message']",
                "[data-role='assistant']",
                "article",
                "div.assistant",
                "model-response",
                ".model-response-text",
                "div.markdown",
                "[class*='response']"
            ]
            for s in fallback_selectors:
                try:
                    elems = await page.query_selector_all(s)
                    for elem in reversed(elems):
                        text = await elem.inner_text()
                        if text and "🟩" in text and "🔚" in text:
                            if "CRITICAL PROTOCOL RULES" not in text and "<end of MMRC system prompt>" not in text:
                                return self._filter_system_prompt(text.strip())
                except Exception:
                    continue
            return "No response text extracted from DOM."
        except Exception as e:
            self._log_message(f"[RESPONSE] Error getting latest response: {str(e)}", is_system_log=True)
            return "No response text extracted from DOM."

    def _filter_system_prompt(self, text):
        if "CRITICAL PROTOCOL RULES" in text or "<end of MMRC system prompt>" in text:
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

    async def _wait_for_response(self, page, node_name, timeout=45):
        """Wait for response with configurable timeout."""
        last_len = 0
        stable = 0
        max_turns = 25 if node_name == "Grok" else min(timeout, 45)

        start_time = asyncio.get_event_loop().time()
        for _ in range(max_turns):
            await asyncio.sleep(1.0)
            
            # Check for timeout
            if asyncio.get_event_loop().time() - start_time > timeout:
                return False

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
                    return True

        return False

if __name__ == "__main__":
    root = tk.Tk()
    app = MMRCBridge(root)
    root.mainloop()