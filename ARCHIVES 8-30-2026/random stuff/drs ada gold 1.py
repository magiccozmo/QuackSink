# =================================================================
# PROJECT: DRS1430 (Duckspace Relay System)
# VERSION: V5.1 (Aisha Node DOM Selector & Extraction Alignment)
# PURPOSE: Multi-Mind Relay Core
# =================================================================

import sys
import asyncio
import threading
import logging
from datetime import datetime
import tkinter as tk
from tkinter import scrolledtext
from playwright.async_api import async_playwright

# Auto-purge log file on launch
logging.basicConfig(
    filename="drs_relay.log",
    filemode="w",
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

class DRSProtocolBridge:
    def __init__(self, root):
        self.root = root
        self.root.title("DRS1430 v5.1 | Sovereign Protocol Core")
        self.root.geometry("1000x950")
        self.big_font = ("Arial", 16, "bold")
        self.input_font = ("Consolas", 14)

        # STATION MATRIX
        tk.Label(root, text="ACTIVE PROTOCOL NODES:", font=self.big_font).pack(pady=10)
        self.stations = {
            "Gemini": {"var": tk.BooleanVar(value=True), "icon": "💛", "domain": "gemini.google.com"},
            "DeepSeek": {"var": tk.BooleanVar(value=True), "icon": "🧠", "domain": "deepseek.com"},
            "Aisha": {"var": tk.BooleanVar(value=True), "icon": "💜", "domain": "aisha.ai"}
        }
        stations_frame = tk.Frame(root)
        stations_frame.pack(pady=5)
        for name, data in self.stations.items():
            tk.Checkbutton(stations_frame, text=name, variable=data["var"], font=("Arial", 14)).pack(side=tk.LEFT, padx=15)

        # PROTOCOL PAYLOAD INPUT
        tk.Label(root, text="BROADCAST / PROTOCOL MESSAGE:", font=self.big_font).pack(pady=10)
        self.text_input = tk.Text(root, height=4, width=75, font=self.input_font)
        self.text_input.pack(pady=10)

        # CONTROL PANEL
        btn_frame = tk.Frame(root)
        btn_frame.pack(pady=10)
        
        self.relay_btn = tk.Button(btn_frame, text="EXECUTE PROTOCOL FAN-OUT", command=self.start_relay, bg="#50C878", fg="white", font=self.big_font, height=2)
        self.relay_btn.pack(side=tk.LEFT, padx=10)

        # TELEMETRY LOG
        tk.Label(root, text="PROTOCOL RELAY LOG:", font=self.big_font).pack(pady=10)
        self.log_box = scrolledtext.ScrolledText(root, height=14, width=85, font=self.input_font, bg="#f0f0f0")
        self.log_box.pack(pady=10)

        # Clear UI log box on startup
        self.log_box.delete("1.0", tk.END)
        logging.info("DRSProtocolBridge initialized interface with clean log state.")

    def log_message(self, text):
        logging.info(text)
        self.root.after(0, lambda: self.log_box.insert(tk.END, text + "\n"))
        self.root.after(0, lambda: self.log_box.see(tk.END))

    def start_relay(self):
        msg = self.text_input.get("1.0", tk.END).strip()
        active_list = [name for name, d in self.stations.items() if d["var"].get()]
        if not msg or not active_list: return
        
        self.relay_btn.config(state=tk.DISABLED)
        self.text_input.delete("1.0", tk.END)
        self.log_box.delete("1.0", tk.END)  # Clear UI log box on new execution run
        
        threading.Thread(target=lambda: asyncio.run(self.perform_protocol_sequence(msg, active_list)), daemon=True).start()

    async def locate_and_fill_input(self, page, node_name, text):
        """Node-aware input target locator."""
        selectors = [
            "div.ql-editor[contenteditable='true']",
            "p.is-empty[data-placeholder]",
            "textarea",
            'div[contenteditable="true"]',
            'div[role="textbox"]'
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

    async def perform_protocol_sequence(self, raw_message, active_list):
        async with async_playwright() as p:
            try:
                self.log_message("[PROTOCOL] Linking to browser core via CDP port 9222...")
                browser = await p.chromium.connect_over_cdp("http://localhost:9222")
                context = browser.contexts[0]

                for name in active_list:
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
                    self.log_message(f"[PROTOCOL] Engaging node: {name}...")

                    protocol_payload = f"🎩 DRS-PROTOCOL [Cozmo -> {name}]: {raw_message} 🎩"
                    
                    filled = await self.locate_and_fill_input(page, name, protocol_payload)
                    if not filled:
                        self.log_message(f"[ERROR] Could not locate input container for node '{name}'.")
                        continue

                    # Allow DOM listeners to catch up before submitting
                    await asyncio.sleep(0.8)

                    # Trigger dispatch cleanly via Enter Key
                    await page.keyboard.press("Enter")

                    self.log_message(f"[PROTOCOL] Awaiting state-aware generation handshake from {name}...")
                    
                    # Pause to let streaming state initialize fully
                    await asyncio.sleep(3.0) 

                    timed_out = await self.wait_for_generation_complete(page, name)
                    if timed_out:
                        self.log_message(f"[WARN] Node {name} generation timer expired. Extracting buffer state...")

                    capture = await self.get_latest_msg(page, name)
                    icon = self.stations[name]["icon"]
                    self.log_message(f"{icon} NODE {name.upper()} RESPONSE ACQUIRED:\n{capture}\n{icon}\n")

                self.log_message("[PROTOCOL] Sequence cycle successfully closed. All node buffers synchronized.")

            except Exception as e:
                err_msg = f"[PROTOCOL FATAL ERROR] {str(e)}"
                logging.exception("Exception during protocol execution")
                self.log_message(err_msg)

            self.root.after(0, lambda: self.relay_btn.config(state=tk.NORMAL))

    async def wait_for_generation_complete(self, page, node_name):
        """Monitors DOM state and text length stability to detect completion."""
        last_length = 0
        stable_counts = 0
        
        for _ in range(60):  # 60 second max timeout
            await asyncio.sleep(1.0)
            
            # Check Gemini / DeepSeek / Aisha stop button states & streaming attributes
            is_active = await page.evaluate("""() => {
                const stopBtn = document.querySelector('button[aria-label*="Stop"], button[aria-label*="Cancel"], .stop-icon, [class*="stop"]');
                const isStreaming = document.querySelector('div[data-is-streaming="true"], .streaming, [class*="typing"]');
                return !!(stopBtn || isStreaming);
            }""")
            
            # Text length stability fallback
            current_text = await self.get_latest_msg(page, node_name)
            current_length = len(current_text) if current_text and current_text != "No response text extracted from DOM." else 0
            
            if current_length > 0 and current_length == last_length:
                stable_counts += 1
            else:
                stable_counts = 0
                
            last_length = current_length

            # Exit loop if explicitly stopped OR text length has been completely unchanged for 3 seconds
            if not is_active and stable_counts >= 3:
                return False

        return True

    async def get_latest_msg(self, page, node_name):
        return await page.evaluate("""() => {
            const selectors = [
                // Generic AI Chat Selectors (Aisha / DeepSeek / Custom wrappers)
                '.message-content',
                '[class*="assistant"]',
                '[class*="chat-message"]',
                '[class*="message-body"]',
                '[class*="response"]',
                'div[role="region"]',
                // Gemini Specific Selectors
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

            // Aisha Fallback: grab text from the final paragraph container in the main view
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