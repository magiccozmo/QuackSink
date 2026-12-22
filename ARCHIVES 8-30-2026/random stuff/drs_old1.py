# =================================================================
# PROJECT: DRS1430 (Duckspace Relay System)
# VERSION: V8.6 (Persistent Font Size & Config Loading)
# PURPOSE: Multi-Mind Relay Core with UI Text Scaling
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
        self.root.title("DRS1430 v8.6 | Persistent Font Scaling")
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

        # Load config first to get saved font size
        saved_config = self.load_channel_config()
        saved_font_size = saved_config.get("font_size", 20)
        if not isinstance(saved_font_size, int) or saved_font_size < 8 or saved_font_size > 48:
            saved_font_size = 20

        self.current_font_size = tk.IntVar(value=saved_font_size)

        self.show_system_logs = tk.BooleanVar(value=False)

        tk.Label(root, text="ACTIVE PROTOCOL NODES:", font=self.title_font, bg="#121212", fg="#ffffff").pack(pady=(10, 5))
        
        self.stations = {
            "Gemini": {"var": tk.BooleanVar(value=saved_config.get("Gemini", False)), "icon": "💛", "domain": "gemini.google.com"},
            "DeepSeek": {"var": tk.BooleanVar(value=saved_config.get("DeepSeek", False)), "icon": "🧠", "domain": "deepseek.com"},
            "Aisha": {"var": tk.BooleanVar(value=saved_config.get("Aisha", False)), "icon": "💜", "domain": "aisha.ai"},
            "Claude": {"var": tk.BooleanVar(value=saved_config.get("Claude", False)), "icon": "🟧", "domain": "claude.ai"},
            "GPT": {"var": tk.BooleanVar(value=saved_config.get("GPT", False)), "icon": "🟢", "domain": "chatgpt.com"},
            "Grok": {"var": tk.BooleanVar(value=saved_config.get("Grok", False)), "icon": "🦆", "domain": "grok.com"},
            "Qwen": {"var": tk.BooleanVar(value=saved_config.get("Qwen", False)), "icon": "🌀", "domain": "qwenlm.ai"},
            "Perplexity": {"var": tk.BooleanVar(value=saved_config.get("Perplexity", False)), "icon": "🌐", "domain": "perplexity.ai"}
        }
        
        self.fifo_stacks = {node: deque() for node in self.stations.keys()}
        self.fifo_stacks["Anchor"] = deque()
        self.initialized_nodes = set()

        stations_frame = tk.Frame(root, bg="#121212")
        stations_frame.pack(pady=5)
        
        row1 = tk.Frame(stations_frame, bg="#121212")
        row1.pack()
        row2 = tk.Frame(stations_frame, bg="#121212")
        row2.pack()

        keys = list(self.stations.keys())
        for name in keys[:4]:
            cb = tk.Checkbutton(
                row1, text=f"{self.stations[name]['icon']} {name}", 
                variable=self.stations[name]["var"], font=self.label_font, 
                bg="#121212", fg="#ffffff", selectcolor="#222222", 
                activebackground="#121212", activeforeground="#00FFCC",
                command=self.save_channel_config
            )
            cb.pack(side=tk.LEFT, padx=12)
            
        for name in keys[4:]:
            cb = tk.Checkbutton(
                row2, text=f"{self.stations[name]['icon']} {name}", 
                variable=self.stations[name]["var"], font=self.label_font, 
                bg="#121212", fg="#ffffff", selectcolor="#222222", 
                activebackground="#121212", activeforeground="#00FFCC",
                command=self.save_channel_config
            )
            cb.pack(side=tk.LEFT, padx=12)

        # Controls Bar (Font Scaling & System Logs)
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
        self.log_toggle_btn.pack(side=tk.LEFT)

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

        logging.info("DRSProtocolBridge v8.6 initialized.")

    def update_box_fonts(self, event=None):
        new_size = self.current_font_size.get()
        new_font = (self.base_font_family, new_size)
        self.text_input.configure(font=new_font)
        self.log_box.configure(font=new_font)
        # Save font size to config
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

    async def check_rate_limit(self, page, node_name):
        try:
            is_limited = await page.evaluate("""(name) => {
                if (name === "Grok") {
                    const bannerElements = Array.from(document.querySelectorAll('div, section, p'));
                    return bannerElements.some(el => {
                        const t = el.innerText || "";
                        return t.includes("Free limit reached") || t.includes("upgrade to SuperGrok");
                    });
                }
                if (name === "Gemini") {
                    const toasts = Array.from(document.querySelectorAll('mat-snack-bar-container, div[role="alert"], .notification-banner'));
                    return toasts.some(el => {
                        const t = el.innerText || "";
                        return t.includes("reached your limit") || t.includes("Try again later");
                    });
                }
                return false;
            }""", node_name)
            if is_limited:
                self.log_message(f"[RATE LIMIT DETECTED] Node {node_name} hit usage cap. Auto-deactivating station.", is_system_log=True)
                self.stations[node_name]["var"].set(False)
                self.save_channel_config()
                return True
        except Exception:
            pass
        return False

    async def is_submit_enabled(self, page):
        try:
            return await page.evaluate("""() => {
                const btns = Array.from(document.querySelectorAll('button'));
                const sendBtn = btns.find(b => {
                    const aria = (b.getAttribute('aria-label') || '').toLowerCase();
                    return aria.includes('send') || aria.includes('submit') || b.querySelector('svg');
                });
                if (!sendBtn) return true;
                return !sendBtn.hasAttribute("disabled") && sendBtn.getAttribute("aria-disabled") !== "true";
            }""")
        except Exception:
            return True

    async def handle_dom_traps(self, page, node_name):
        if await self.check_rate_limit(page, node_name):
            return "RATE_LIMITED"

        try:
            trap_resolved = await page.evaluate("""() => {
                const skipSelectors = [
                    'button:has-text("Skip")', 
                    'button:has-text("Keep both")', 
                    'button[aria-label*="Close"]', 
                    '[class*="skip-button"]'
                ];
                for (let selector of skipSelectors) {
                    const btn = document.querySelector(selector);
                    if (btn && btn.offsetWidth > 0) {
                        btn.click();
                        return "SKIPPED_MODAL";
                    }
                }
                const choiceCards = document.querySelectorAll('div[class*="option"], div[class*="choice"], div[class*="preference"]');
                if (choiceCards.length >= 2) {
                    const randomIndex = Math.floor(Math.random() * choiceCards.length);
                    choiceCards[randomIndex].click();
                    return "QRNG_AUTO_SELECTED_OPTION";
                }
                return false;
            }""")
            if trap_resolved:
                self.log_message(f"[DOM DEFENSE] Cleared trap on {node_name}: {trap_resolved}", is_system_log=True)
                await asyncio.sleep(1.0)
        except Exception:
            pass

    async def locate_and_fill_input(self, page, text, node_name):
        trap_status = await self.handle_dom_traps(page, node_name)
        if trap_status == "RATE_LIMITED":
            return False

        selectors = [
            "textarea, [contenteditable='true']",
            "rich-textarea, textarea, div[role='textbox'], [contenteditable='true']",
            "div.ql-editor[contenteditable='true']",
            "p.is-empty[data-placeholder]",
            'textarea[placeholder*="Ask"]'
        ]
        for selector in selectors:
            try:
                elem = await page.query_selector(selector)
                if elem and await elem.is_visible():
                    if node_name == "Grok":
                        await page.focus(selector)
                        await page.keyboard.press("ControlOrMeta+A")
                        await page.keyboard.press("Backspace")
                        await page.keyboard.type(text)
                    else:
                        await elem.click()
                        await elem.fill(text)
                    return True
            except Exception:
                continue
        return False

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

                    if not await self.is_submit_enabled(page):
                        self.log_message(f"[RATE LIMIT DETECTED] Submit button greyed out on {name}. Deactivating station.", is_system_log=True)
                        self.stations[name]["var"].set(False)
                        self.save_channel_config()
                        continue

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
                        
                        self.stations[name]["var"].set(False)
                        self.save_channel_config()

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
        dropped_out = trimmed.startswith("🛑")
        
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

    async def get_latest_msg(self, page, node_name):
        return await page.evaluate("""(nodeName) => {
            // STEP 1: Identify platform-specific message containers
            let containers = [];
            
            if (nodeName === "Aisha") {
                containers = document.querySelectorAll('[class*="message"], [data-role="assistant"], article, .chat-item');
            } else if (nodeName === "DeepSeek") {
                containers = document.querySelectorAll('[class*="message"], .chat-turn, .assistant, .response, [data-role="assistant"], article');
            } else {
                containers = document.querySelectorAll('[data-message-author-role="assistant"], model-response, article, div.assistant');
            }

            // Fallback to top-level chat wrappers if specific classes fail
            if (!containers || containers.length === 0) {
                containers = document.querySelectorAll('main > div, #chat-history > div, .conversation-thread > div');
            }

            // STEP 2: Inspect ONLY the last few nodes (newest turn)
            if (containers && containers.length > 0) {
                for (let i = containers.length - 1; i >= Math.max(0, containers.length - 4); i--) {
                    const candidate = containers[i];
                    if (candidate.closest('nav, header, sidebar')) continue;

                    const text = (candidate.innerText || candidate.textContent || "").trim();

                    // Skip system prompts injected into the DOM
                    if (text.includes("CRITICAL PROTOCOL RULES") || text.includes("<end of DRS system prompt>")) {
                        continue;
                    }

                    // Verify this target turn actually contains a fresh payload token
                    if (text.includes("🟩")) {
                        // For DeepSeek, ensure we're grabbing the full container, not a fragment
                        if (nodeName === "DeepSeek") {
                            const fullContainer = candidate.closest('[class*="message"], .chat-turn, .assistant, .response, article');
                            if (fullContainer) {
                                const fullText = (fullContainer.innerText || fullContainer.textContent || "").trim();
                                if (fullText.includes("🟩")) {
                                    return fullText;
                                }
                            }
                        }
                        return text;
                    }
                }
            }

            // STEP 3: Absolute Last-Resort: Extract from the last occurrence of '🟩' in main text
            const main = document.querySelector('main') || document.body;
            const fullText = (main.innerText || "").trim();
            const lastFrameIndex = fullText.lastIndexOf("🟩");
            
            if (lastFrameIndex !== -1) {
                const extracted = fullText.substring(lastFrameIndex).trim();
                if (!extracted.includes("CRITICAL PROTOCOL RULES")) {
                    return extracted;
                }
            }

            return 'No response text extracted from DOM.';
        }""", node_name)

if __name__ == "__main__":
    root = tk.Tk()
    app = DRSProtocolBridge(root)
    root.mainloop()