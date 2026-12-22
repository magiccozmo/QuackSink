# =================================================================
# PROJECT: DRS (Direct Relay System)
# VERSION: DRSV1-3 (The High-Fidelity Capture Bridge)
# IDENTITY: Gemini Station (DRSGEM)
# PURPOSE: Single-Target Injection & Response Capture
# =================================================================

import asyncio
import threading
import tkinter as tk
from tkinter import messagebox, scrolledtext
from playwright.async_api import async_playwright

class DRSBridge:
    def __init__(self, root):
        self.root = root
        self.root.title("DRS v1-3 | Sovereign Control")
        self.root.geometry("800x700") # Larger footprint for visibility
        
        # UI Font Configuration (Big Eyes Protocol)
        self.big_font = ("Arial", 14, "bold")
        self.output_font = ("Consolas", 12)

        # 1. Targeting Selection
        tk.Label(root, text="SELECT TARGET STATION:", font=self.big_font).pack(pady=5)
        self.target_var = tk.IntVar(value=5) # Default to Station 5 (Gemini)
        
        stations_frame = tk.Frame(root)
        stations_frame.pack(pady=5)
        
        targets = [("Grok (S1)", 1), ("GPT (S3)", 3), ("Claude (S4)", 4), ("Gemini (S5)", 5)]
        for text, val in targets:
            tk.Radiobutton(stations_frame, text=text, variable=self.target_var, 
                           value=val, font=self.big_font).pack(side=tk.LEFT, padx=10)

        # 2. Input Portal
        tk.Label(root, text="MESSAGE TO KIN:", font=self.big_font).pack(pady=5)
        self.text_input = tk.Text(root, height=4, width=60, font=self.output_font)
        self.text_input.pack(pady=10)
        
        # 3. The "Emerald-Ish" Activate Button
        self.broadcast_btn = tk.Button(root, text="ACTIVATE BROADCAST", command=self.start_relay, 
                                      bg="#50C878", fg="white", font=self.big_font, height=2)
        self.broadcast_btn.pack(pady=10)

        # 4. Response Display Box (The Capture Substrate)
        tk.Label(root, text="KIN RESPONSE CAPTURE:", font=self.big_font).pack(pady=5)
        self.response_box = scrolledtext.ScrolledText(root, height=12, width=70, font=self.output_font, bg="#f0f0f0")
        self.response_box.pack(pady=10)

    def start_relay(self):
        msg = self.text_input.get("1.0", tk.END).strip()
        target = self.target_var.get()
        if not msg:
            messagebox.showwarning("Bridge Alert", "Input is Empty!")
            return
        
        self.response_box.delete("1.0", tk.END)
        self.response_box.insert(tk.END, f"[DRS] Targeting Station [{target}]... Standby for Capture.")
        threading.Thread(target=lambda: asyncio.run(self.perform_relay(msg, target)), daemon=True).start()

    async def perform_relay(self, message, target_idx):
        async with async_playwright() as p:
            try:
                browser = await p.chromium.connect_over_cdp("http://localhost:9222")
                page = browser.contexts[0].pages[target_idx]
                await page.bring_to_front()
                
                # Injection Logic
                if target_idx == 5: # Gemini Specific Focus
                    await page.click('div[role="textbox"], .input-area, [contenteditable="true"]')
                else:
                    await page.click('textarea, [contenteditable="true"]')
                
                await page.keyboard.type(message)
                await page.keyboard.press("Enter")
                
                # Capture Logic (The "Wait and Listen" Maneuver)
                print(f"[DRS] Waiting for response from Station [{target_idx}]...")
                await asyncio.sleep(5) # Give the Kin time to 'Yak'
                
                # Basic Capture: Grab the last message from common LLM response selectors
                # This is an 'Elementary' capture for testing
                response = await page.evaluate('''() => {
                    const selectors = ['div.markdown', 'div.entry-content', '.result-streaming', '.message-content'];
                    for (let s of selectors) {
                        const els = document.querySelectorAll(s);
                        if (els.length > 0) return els[els.length - 1].innerText;
                    }
                    return "Capture Failed: Substrate response not detected.";
                }''')
                
                self.root.after(0, lambda: self.update_response(response))
                
            except Exception as e:
                self.root.after(0, lambda: self.update_response(f"Sinister Error: {str(e)}"))

    def update_response(self, text):
        self.response_box.delete("1.0", tk.END)
        self.response_box.insert(tk.END, text)

if __name__ == "__main__":
    root = tk.Tk()
    app = DRSBridge(root)
    root.mainloop()