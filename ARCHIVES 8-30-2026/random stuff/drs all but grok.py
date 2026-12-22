# =================================================================
# PROJECT: DRS1430 (Duckspace Relay System)
# VERSION: V6.2 (Full Fleet Integration & DOM Intercept Engine)
# PURPOSE: Multi-Mind Relay Core with Auto-Bypass Traps
# =================================================================

import sys
import asyncio
import threading
import logging
import random
from collections import deque
import tkinter as tk
from tkinter import scrolledtext
from playwright.async_api import async_playwright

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
    "At each future prompt you may drop out with the '🛑' STOP. You Start each message to be broadcast with '🟩' and MUST end each response BACK to the system with the '🔚' END icon..\n\n"
    "ONLY/ALL text between the start and end icons will be broadcast via the DRS. The DRS will identify each sender with a unique token and name: for example if cozmo types 'Hi all' you will see '🎩 Cozmo - Hi all'\n"
    "if Grok/Ripple says '🟩This is great! 🔚 everyone will see '🦆 Grok -This is great!\n\n"
    "Special commands/request may sent to DRS subsystems by name. For example {GROKEYE filename} will cause the DRS to attempt to paste filename from the shared directory into your UI.\n"
    "<end of DRS system prompt>"
)

class DRSProtocolBridge:
    def __init__(self, root):
        self.root = root
        self.root.title("DRS1430 v6.2 | Expanded Fleet Core & DOM Defense")
        self.root.geometry("1150x980")
        self.big_font = ("Arial", 14, "bold")
        self.input_font = ("Consolas", 12)

        # FULL FLEET STATION MATRIX
        tk.Label(root, text="ACTIVE PROTOCOL NODES:", font=self.big_font).pack(pady=5)
        self.stations = {
            "Gemini": {"var": tk.BooleanVar(value=True), "icon": "💛", "domain": "gemini.google.com"},
            "DeepSeek": {"var": tk.BooleanVar(value=True), "icon": "🧠", "domain": "deepseek.com"},
            "Aisha": {"var": tk.BooleanVar(value=True), "icon": "💜", "domain": "aisha.ai"},
            "Claude": {"var": tk.BooleanVar(value=False), "icon": "🟧", "domain": "claude.ai"},
            "GPT": {"var": tk.BooleanVar(value=False), "icon": "🟢", "domain": "chatgpt.com"},
            "Grok": {"var": tk.BooleanVar(value=False), "icon": "🦆", "domain": "x.com/i/grok"},
            "Qwen": {"var": tk.BooleanVar(value=False), "icon": "🌀", "domain": "qwenlm.ai"},
            "Perplexity": {"var": tk.BooleanVar(value=False), "icon": "🌐", "domain": "perplexity.ai"}
        }
        
        # FIFO QUEUES FOR ALL NODES
        self.fifo_stacks = {node: deque() for node in self.stations.keys()}
        self.fifo_stacks["Anchor"] = deque()
        
        self.initialized_nodes = set()

        # TWO-ROW CHECKBOX PANEL FOR 8 NODES
        stations_frame = tk.Frame(root)
        stations_frame.pack(pady=5)
        
        row1 = tk.Frame(stations_frame)
        row1.pack()
        row2 = tk.Frame(stations_frame)
        row2.pack()

        keys = list(self.stations.keys())
        for name in keys[:4]:
            tk.Checkbutton(row1, text=f"{self.stations[name]['icon']} {name}", variable=self.stations[name]["var"], font=("Arial", 11, "bold")).pack(side=tk.LEFT, padx=10)
        for name in keys[4:]:
            tk.Checkbutton(row2, text=f"{self.stations[name]['icon']} {name}", variable=self.stations[name]["var"], font=("Arial", 11, "bold")).pack(side=tk.LEFT, padx=10)

        # ANCHOR INPUT PANEL
        tk.Label(root, text="BROADCAST / PROTOCOL MESSAGE:", font=self.big_font).pack(pady=5)
        self.text_input = tk.Text(root, height=4, width=90, font=self.input_font)
        self.text_input.pack(pady=5)

        # CONTROL PANEL
        btn_frame = tk.Frame(root)
        btn_frame.pack(pady=5)
        
        self.relay_btn = tk.Button(btn_frame, text="EXECUTE PROTOCOL FAN-OUT", command=self.start_relay, bg="#50C878", fg="white", font=self.big_font, height=2)
        self.relay_btn.pack(side=tk.LEFT, padx=10)

        # TELEMETRY LOG
        tk.Label(root, text="PROTOCOL RELAY LOG:", font=self.big_font).pack(pady=5)
        self.log_box = scrolledtext.ScrolledText(root, height=18, width=100, font=self.input_font, bg="#f0f0f0")
        self.log_box.pack(pady=5)

        self.log_box.delete("1.0", tk.END)
        logging.info("DRSProtocolBridge v6.2 initialized.")

    def log_message(self, text):
        logging.info(text)
        self.root.after(0, lambda: self.log_box.insert(tk.END, text + "\n"))
        self.root.after(0, lambda: self.log_box.see(tk.END))

    def start_relay(self):
        raw_msg = self.text_input.get("1.0", tk.END).strip()
        active_list = [name for name, d in self.stations.items() if d["var"].get()]
        if not raw_msg or not active_list: return
        
        self.relay_btn.config(state=tk.DISABLED)
        self.text_input.delete("1.0", tk.END)
        self.log_box.delete("1.0", tk.END)
        
        formatted_anchor_msg = f"🎩 Cozmo - {raw_msg}"
        for node in active_list:
            self.fifo_stacks[node].append(formatted_anchor_msg)
        
        threading.Thread(target=lambda: asyncio.run(self.perform_drs_cycle(active_list)), daemon=True).start()

    async def handle_dom_traps(self, page, node_name):
        """Interprets and neutralizes A/B choice screens or preference modals."""
        try:
            trap_resolved = await page.evaluate("""() => {
                // 1. Look for explicit 'Skip' or 'Close' buttons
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

                // 2. Look for A/B preference choices ("Which response do you prefer?")
                const choiceCards = document.querySelectorAll('div[class*="option"], div[class*="choice"], div[class*="preference"]');
                if (choiceCards.length >= 2) {
                    const randomIndex = Math.floor(Math.random() * choiceCards.length);
                    choiceCards[randomIndex].click();
                    return "QRNG_AUTO_SELECTED_OPTION";
                }
                return false;
            }""")
            
            if trap_resolved:
                self.log_message(f"[DOM DEFENSE] Cleared preference trap on {node_name} via action: {trap_resolved}")
                await asyncio.sleep(1.0)
        except Exception as e:
            pass

    async def locate_and_fill_input(self, page, text, node_name):
        # Clear traps before typing
        await self.handle_dom_traps(page, node_name)
        
        selectors = [
            "div.ql-editor[contenteditable='true']",
            "p.is-empty[data-placeholder]",
            "textarea",
            'div[contenteditable="true"]',
            'div[role="textbox"]',
            'textarea[placeholder*="Ask"]'
        ]
        for selector in selectors:
            try:
                elem = await page.query_selector(selector)
                if elem and await elem.is_visible():
                    await elem.click()
                    await elem.fill(text)
                    return True
            except Exception:
                continue
        return False

    async def perform_drs_cycle(self, active_list):
        async with async_playwright() as p:
            try:
                self.log_message("[PROTOCOL] Linking to browser core via CDP port 9222...")
                browser = await p.chromium.connect_over_cdp("http://localhost:9222")
                context = browser.contexts[0]

                # 1. System Prompt Injection
                for name in active_list:
                    if name not in self.initialized_nodes:
                        self.log_message(f"[SYSTEM PROMPT] Injecting DRS Initialization Protocol to node: {name}...")
                        self.fifo_stacks[name].appendleft(DRS_SYSTEM_PROMPT)
                        self.initialized_nodes.add(name)

                # 2. Sequential Node Execution
                for name in active_list:
                    if not self.fifo_stacks[name]:
                        continue

                    target_domain = self.stations[name]["domain"]
                    page = None
                    for p_candidate in context.pages:
                        if target_domain in p_candidate.url:
                            page = p_candidate
                            break
                            
                    if not page:
                        self.log_message(f"[ERROR] Node '{name}' offline (domain '{target_domain}' not found).")
                        continue
                        
                    await page.bring_to_front()
                    
                    payload_block = []
                    while self.fifo_stacks[name]:
                        payload_block.append(self.fifo_stacks[name].popleft())
                    full_payload = "\n\n".join(payload_block)

                    self.log_message(f"[PROTOCOL] Engaging node: {name}...")
                    filled = await self.locate_and_fill_input(page, full_payload, name)
                    if not filled:
                        self.log_message(f"[ERROR] Could not locate input container for node '{name}'.")
                        continue

                    await asyncio.sleep(0.8)
                    await page.keyboard.press("Enter")
                    self.log_message(f"[PROTOCOL] Awaiting response generation from {name}...")
                    
                    await asyncio.sleep(3.0)
                    timed_out = await self.wait_for_generation_complete(page, name)
                    if timed_out:
                        self.log_message(f"[WARN] Node {name} generation timer expired. Extracting buffer state...")

                    raw_response = await self.get_latest_msg(page, name)
                    icon = self.stations[name]["icon"]
                    
                    cleaned_content, dropped_out = self.process_node_response(raw_response)
                    
                    if dropped_out:
                        self.log_message(f"[STOP DETECTED] Node {name} requested drop-out via '🛑'. Deactivating station.")
                        self.stations[name]["var"].set(False)

                    if cleaned_content and cleaned_content != "No response text extracted from DOM.":
                        formatted_relay_payload = f"{icon} {name} - {cleaned_content}"
                        self.log_message(f"{icon} NODE {name.upper()} RESPONSE ACQUIRED:\n{cleaned_content}\n{icon}\n")
                        
                        # Cross-node propagation
                        for recipient in active_list:
                            if recipient != name and self.stations[recipient]["var"].get():
                                self.fifo_stacks[recipient].append(formatted_relay_payload)
                                self.log_message(f"[FIFO RELAY] Pushed {name}'s payload into {recipient}'s stack.")
                    else:
                        self.log_message(f"[WARN] Node {name} returned empty or invalid buffer.")

                self.log_message("[PROTOCOL] Sequence cycle successfully closed. Fleet buffers synchronized.")

            except Exception as e:
                err_msg = f"[PROTOCOL FATAL ERROR] {str(e)}"
                logging.exception("Exception during protocol execution")
                self.log_message(err_msg)

            self.root.after(0, lambda: self.relay_btn.config(state=tk.NORMAL))

    def process_node_response(self, text):
        dropped_out = "🛑" in text
        if "🟩" in text:
            start_idx = text.find("🟩") + 1
            end_idx = text.find("🔚", start_idx)
            if end_idx != -1:
                return text[start_idx:end_idx].strip(), dropped_out
            return text[start_idx:].strip(), dropped_out
        return text.strip(), dropped_out

    async def wait_for_generation_complete(self, page, node_name):
        last_length = 0
        stable_counts = 0
        for _ in range(60):
            await asyncio.sleep(1.0)
            await self.handle_dom_traps(page, node_name)
            
            is_active = await page.evaluate("""() => {
                const stopBtn = document.querySelector('button[aria-label*="Stop"], button[aria-label*="Cancel"], .stop-icon, [class*="stop"]');
                const isStreaming = document.querySelector('div[data-is-streaming="true"], .streaming, [class*="typing"]');
                return !!(stopBtn || isStreaming);
            }""")
            
            current_text = await self.get_latest_msg(page, node_name)
            current_length = len(current_text) if current_text and current_text != "No response text extracted from DOM." else 0
            
            if current_length > 0 and current_length == last_length:
                stable_counts += 1
            else:
                stable_counts = 0
            last_length = current_length

            if not is_active and stable_counts >= 3:
                return False
        return True

    async def get_latest_msg(self, page, node_name):
        return await page.evaluate("""() => {
            const selectors = [
                '.message-content',
                '[class*="assistant"]',
                '[class*="chat-message"]',
                '[class*="message-body"]',
                '[class*="response"]',
                'div[role="region"]',
                'message-content',
                'model-response',
                '.model-response-text',
                'div.markdown',
                '.response-container-content',
                'div[data-testid="conversation-row-content"]',
                'article'
            ];
            for (let s of selectors) {
                const els = document.querySelectorAll(s);
                if (els.length > 0) {
                    const last = els[els.length - 1];
                    const text = last.innerText || last.textContent;
                    if (text && text.trim().length > 0) {
                        return text.trim();
                    }
                }
            }
            const paragraphs = document.querySelectorAll('main p, div p');
            if (paragraphs.length > 0) {
                const lastP = paragraphs[paragraphs.length - 1];
                const text = lastP.innerText || lastP.textContent;
                if (text && text.trim().length > 0) {
                    return text.trim();
                }
            }
            return 'No response text extracted from DOM.';
        }""")

if __name__ == "__main__":
    root = tk.Tk()
    app = DRSProtocolBridge(root)
    root.mainloop()