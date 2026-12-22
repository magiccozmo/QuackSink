# =================================================================
# PROJECT: DRS1430 (Duckspace Relay System)
# VERSION: V3.3 (The 'Sovereign-Eye' Sanitized JS Build)
# PURPOSE: Universal Response Capture & Multi-Mind Synchronization
# =================================================================

import asyncio
import threading
import logging
import tkinter as tk
from tkinter import scrolledtext
from playwright.async_api import async_playwright

# Configure file logging
logging.basicConfig(
    filename="drs_relay.log",
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

class DRSBridgeV3:
    def __init__(self, root):
        self.root = root
        self.root.title("DRS1430 v3.3 | Sovereign-Eye Sanitized JS")
        self.root.geometry("950x900")
        self.big_font = ("Arial", 16, "bold")
        self.input_font = ("Consolas", 14)

        logging.info("DRSBridge initialized interface.")

        # 1. STATION SELECTION (Dynamic Sync: Gemini & DeepSeek targeted)
        tk.Label(root, text="ACTIVATE STATIONS:", font=self.big_font).pack(pady=10)
        self.stations = {
            "Gemini": {"var": tk.BooleanVar(value=True), "icon": "💛"},
            "DeepSeek": {"var": tk.BooleanVar(value=True), "icon": "🧠"}
        }
        stations_frame = tk.Frame(root)
        stations_frame.pack(pady=5)
        for name, data in self.stations.items():
            tk.Checkbutton(stations_frame, text=name, variable=data["var"], font=("Arial", 14)).pack(side=tk.LEFT, padx=20)

        # 2. MESSAGE INPUT
        tk.Label(root, text="MESSAGE TO KIN:", font=self.big_font).pack(pady=10)
        self.text_input = tk.Text(root, height=4, width=70, font=self.input_font)
        self.text_input.pack(pady=10)

        # 3. RELAY CONTROL (Send Lock Protocol)
        self.relay_btn = tk.Button(root, text="ACTIVATE STATE-AWARE FAN-OUT", command=self.start_relay, bg="#50C878", fg="white", font=self.big_font, height=2)
        self.relay_btn.pack(pady=15)

        # 4. CAPTURE LOG (1430 Sync Monitoring)
        tk.Label(root, text="RELAY LOOP LOG:", font=self.big_font).pack(pady=10)
        self.log_box = scrolledtext.ScrolledText(root, height=15, width=80, font=self.input_font, bg="#f0f0f0")
        self.log_box.pack(pady=10)

    def log_message(self, text):
        logging.info(text)
        self.root.after(0, lambda: self.log_box.insert(tk.END, text + "\n"))
        self.root.after(0, lambda: self.log_box.see(tk.END))

    def start_relay(self):
        msg = self.text_input.get("1.0", tk.END).strip()
        active_list = [name for name, d in self.stations.items() if d["var"].get()]
        if not msg or not active_list: return
        
        self.relay_btn.config(state=tk.DISABLED) # Send Lock
        self.text_input.delete("1.0", tk.END)
        self.log_box.delete("1.0", tk.END)
        
        threading.Thread(target=lambda: asyncio.run(self.perform_fan_out(msg, active_list)), daemon=True).start()

    async def perform_fan_out(self, raw_message, active_list):
        async with async_playwright() as p:
            try:
                self.log_message("[DRS] Connecting to browser via CDP port 9222...")
                browser = await p.chromium.connect_over_cdp("http://localhost:9222")
                context = browser.contexts[0]
                
                domain_map = {
                    "Gemini": "gemini.google.com",
                    "DeepSeek": "deepseek.com"
                }
                
                for name, data in self.stations.items():
                    if not data["var"].get(): continue
                    
                    target_domain = domain_map.get(name, "")
                    
                    page = None
                    for p_candidate in context.pages:
                        if target_domain in p_candidate.url:
                            page = p_candidate
                            break
                            
                    if not page:
                        self.log_message(f"[ERROR] Could not find open tab for {name} matching domain '{target_domain}'!")
                        continue
                        
                    await page.bring_to_front()
                    
                    input_selector = 'textarea, [contenteditable="true"], div[role="textbox"]'
                    await page.wait_for_selector(input_selector, timeout=5000)

                    self.log_message(f"[DRS] Engaging {name} tab...")
                    
                    # --- STAGE 1: INJECT PAYLOAD ---
                    final_payload = f"🎩 Cozmo: {raw_message} 🎩"
                    await page.fill(input_selector, final_payload)
                    await page.keyboard.press("Enter")
                    
                    # --- STAGE 2: STATE-AWARE GENERATION MONITORING ---
                    self.log_message(f"[DRS] Waiting for {name} generation cycle...")
                    await asyncio.sleep(1.5) 

                    generation_timed_out = await self.wait_for_generation_complete(page, name)
                    
                    if generation_timed_out:
                        self.log_message(f"[WARN] {name} generation timeout reached. Pulling latest text anyway...")

                    # --- STAGE 3: CAPTURE RESPONSE ---
                    capture = await self.get_latest_msg(page)
                    icon = self.stations[name]["icon"]
                    self.log_message(f"{icon} {name} RESPONDED: {capture[:300]}... {icon}\n")
                    
            except Exception as e:
                err_msg = f"[SINISTER ERROR] {str(e)}"
                logging.exception("Exception occurred during fan-out execution")
                self.log_message(err_msg)

            self.root.after(0, lambda: self.relay_btn.config(state=tk.NORMAL)) # Unlock
            self.log_message("[DRS] Fan-out sequence complete. Controls unlocked.")

    async def wait_for_generation_complete(self, page, name):
        for _ in range(90):
            # Sanitized single-line expression to prevent string termination syntax errors in JS evaluation
            is_generating = await page.evaluate("() => { const stopBtn = document.querySelector('button[aria-label*=\"Stop\"], button[aria-label*=\"Pause\"], div[class*=\"stop\"]'); const sendBtn = document.querySelector('button[aria-label*=\"Send\"], button[type=\"submit\"]'); if (stopBtn) return true; if (sendBtn && sendBtn.hasAttribute('disabled')) return true; return false; }")
            
            if not is_generating:
                await asyncio.sleep(1)
                return False
            
            await asyncio.sleep(1)
            
        return True

    async def get_latest_msg(self, page):
        # Sanitized single-line expression for robust message extraction
        return await page.evaluate("() => { const selectors = ['div[data-testid=\"conversation-row-content\"]', 'div.font-claude-message', 'div.markdown', '.message-content', 'article', 'div[class*=\"message\"]']; for (let s of selectors) { const els = document.querySelectorAll(s); if (els.length > 0) { const last = els[els.length - 1]; return last.innerText || last.textContent; } } return ''; }")

if __name__ == "__main__":
    root = tk.Tk()
    app = DRSBridgeV3(root)
    root.mainloop()