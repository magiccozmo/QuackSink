# =================================================================
# PROJECT: DRS1430 (Duckspace Relay System)
# VERSION: V4.4 (Auto-Purge Log & Enhanced Generation Handshake)
# PURPOSE: Multi-Mind Relay with Clean Session Initialization
# =================================================================

import asyncio
import threading
import logging
import tkinter as tk
from tkinter import scrolledtext
from playwright.async_api import async_playwright

logging.basicConfig(
    filename="drs_relay.log",
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

class DRSProtocolBridge:
    def __init__(self, root):
        self.root = root
        self.root.title("DRS1430 v4.4 | Sovereign Protocol Core")
        self.root.geometry("1000x950")
        self.big_font = ("Arial", 16, "bold")
        self.input_font = ("Consolas", 14)

        # 1. STATION MATRIX
        tk.Label(root, text="ACTIVE PROTOCOL NODES:", font=self.big_font).pack(pady=10)
        self.stations = {
            "Gemini": {"var": tk.BooleanVar(value=True), "icon": "💛"},
            "DeepSeek": {"var": tk.BooleanVar(value=True), "icon": "🧠"},
            "Aisha": {"var": tk.BooleanVar(value=True), "icon": "💜"}
        }
        stations_frame = tk.Frame(root)
        stations_frame.pack(pady=5)
        for name, data in self.stations.items():
            tk.Checkbutton(stations_frame, text=name, variable=data["var"], font=("Arial", 14)).pack(side=tk.LEFT, padx=15)

        # 2. PROTOCOL PAYLOAD INPUT
        tk.Label(root, text="BROADCAST / PROTOCOL MESSAGE:", font=self.big_font).pack(pady=10)
        self.text_input = tk.Text(root, height=4, width=75, font=self.input_font)
        self.text_input.pack(pady=10)

        # 3. CONTROL PANEL
        btn_frame = tk.Frame(root)
        btn_frame.pack(pady=10)
        
        self.relay_btn = tk.Button(btn_frame, text="EXECUTE PROTOCOL FAN-OUT", command=self.start_relay, bg="#50C878", fg="white", font=self.big_font, height=2)
        self.relay_btn.pack(side=tk.LEFT, padx=10)

        # 4. TELEMETRY LOG
        tk.Label(root, text="PROTOCOL RELAY LOG:", font=self.big_font).pack(pady=10)
        self.log_box = scrolledtext.ScrolledText(root, height=14, width=85, font=self.input_font, bg="#f0f0f0")
        self.log_box.pack(pady=10)

        # FIX A: Clean slate on initialization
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
        self.log_box.delete("1.0", tk.END) # Purge log on every new execution run
        
        threading.Thread(target=lambda: asyncio.run(self.perform_protocol_sequence(msg, active_list)), daemon=True).start()

    async def perform_protocol_sequence(self, raw_message, active_list):
        async with async_playwright() as p:
            try:
                self.log_message("[PROTOCOL] Linking to browser core via CDP port 9222...")
                browser = await p.chromium.connect_over_cdp("http://localhost:9222")
                context = browser.contexts[0]
                
                domain_map = {
                    "Gemini": "gemini.google.com",
                    "DeepSeek": "deepseek.com",
                    "Aisha": "aisha.ai"
                }

                for name in active_list:
                    target_domain = domain_map.get(name, "")
                    page = None
                    for p_candidate in context.pages:
                        if target_domain in p_candidate.url:
                            page = p_candidate
                            break
                            
                    if not page:
                        self.log_message(f"[ERROR] Node '{name}' offline (domain '{target_domain}' not found).")
                        continue
                        
                    await page.bring_to_front()
                    input_selector = 'textarea, [contenteditable="true"], div[role="textbox"]'
                    await page.wait_for_selector(input_selector, timeout=5000)

                    self.log_message(f"[PROTOCOL] Engaging node: {name}...")
                    
                    protocol_payload = f"🎩 DRS-PROTOCOL [Cozmo -> {name}]: {raw_message} 🎩"
                    await page.fill(input_selector, protocol_payload)
                    
                    await page.keyboard.press("Enter")
                    await asyncio.sleep(0.5)
                    
                    await page.evaluate("""() => {
                        const sendIcons = document.querySelectorAll('button[aria-label*="Send"], button[aria-label*="submit"], svg, button svg, .send-button, div[class*="send"]');
                        if (sendIcons.length > 0) {
                            const possibleBtn = sendIcons[sendIcons.length - 1].closest('button') || sendIcons[sendIcons.length - 1];
                            if (possibleBtn && typeof possibleBtn.click === 'function') {
                                possibleBtn.click();
                            }
                        }
                    }""")

                    self.log_message(f"[PROTOCOL] Awaiting state-aware generation handshake from {name}...")
                    
                    # FIX B: Give the UI time to register the active generation state before checking completion
                    await asyncio.sleep(2.0) 

                    timed_out = await self.wait_for_generation_complete(page)
                    if timed_out:
                        self.log_message(f"[WARN] Node {name} generation timer expired. Extracting buffer state...")

                    capture = await self.get_latest_msg(page)
                    icon = self.stations[name]["icon"]
                    self.log_message(f"{icon} NODE {name.upper()} RESPONSE ACQUIRED:\n{capture}\n{icon}\n")

                self.log_message("[PROTOCOL] Sequence cycle successfully closed. All node buffers synchronized.")

            except Exception as e:
                err_msg = f"[PROTOCOL FATAL ERROR] {str(e)}"
                logging.exception("Exception during protocol execution")
                self.log_message(err_msg)

            self.root.after(0, lambda: self.relay_btn.config(state=tk.NORMAL))

    async def wait_for_generation_complete(self, page):
        # Extended check loop looking for explicit thinking/generation indicators to disappear
        for _ in range(120):
            is_generating = await page.evaluate("""() => {
                const stopBtn = document.querySelectorAll('button[aria-label*="Stop"], button[aria-label*="Pause"], div[class*="stop"]');
                const thinkingText = document.body.innerText.includes("Thinking");
                const sendBtn = document.querySelector('button[aria-label*="Send"], button[type="submit"]');
                
                if (stopBtn.length > 0 || thinkingText) return true;
                if (sendBtn && sendBtn.hasAttribute('disabled')) return true;
                return false;
            }""")
            if not is_generating:
                await asyncio.sleep(1.0) # Buffer to let the final DOM paint settle
                return False
            await asyncio.sleep(1.0)
        return True

    async def get_latest_msg(self, page):
        return await page.evaluate("""() => {
            const selectors = [
                'div.message-content', 
                'div[data-testid="conversation-row-content"]', 
                'div.font-claude-message', 
                'div.markdown', 
                'article', 
                'div[class*="message"]',
                'div[class*="chat"]',
                'div[class*="response"]'
            ];
            for (let s of selectors) {
                const els = document.querySelectorAll(s);
                if (els.length > 0) {
                    const last = els[els.length - 1];
                    return last.innerText || last.textContent;
                }
            }
            return 'No text extracted.';
        }""")

if __name__ == "__main__":
    root = tk.Tk()
    app = DRSProtocolBridge(root)
    root.mainloop()