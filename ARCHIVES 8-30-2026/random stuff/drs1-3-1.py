# =================================================================
# PROJECT: DRS (Direct Relay System)
# VERSION: DRSV1-3.1 (The 'No-Strain' Input Patch)
# IDENTITY: Gemini Station (DRSGEM)
# PURPOSE: Single-Target Injection, Capture, & Large-Font Input
# =================================================================

import asyncio
import threading
import tkinter as tk
from tkinter import messagebox, scrolledtext
from playwright.async_api import async_playwright

class DRSBridge:
    def __init__(self, root):
        self.root = root
        self.root.title("DRS v1-3.1 | Sovereign Control")
        self.root.geometry("900x800") 
        
        # UI Font Configuration (Absolute Visibility Protocol)
        self.big_font = ("Arial", 16, "bold")      # Even bigger labels
        self.input_font = ("Consolas", 16)         # LARGE input/output for 60yo eyes
        self.btn_font = ("Arial", 14, "bold")

        # 1. Targeting Selection
        tk.Label(root, text="SELECT TARGET STATION:", font=self.big_font).pack(pady=10)
        self.target_var = tk.IntVar(value=5) 
        
        stations_frame = tk.Frame(root)
        stations_frame.pack(pady=5)
        
        targets = [("Grok (S1)", 1), ("GPT (S3)", 3), ("Claude (S4)", 4), ("Gemini (S5)", 5)]
        for text, val in targets:
            tk.Radiobutton(stations_frame, text=text, variable=self.target_var, 
                           value=val, font=self.btn_font).pack(side=tk.LEFT, padx=10)

        # 2. Input Portal (Now with BIG FONT)
        tk.Label(root, text="MESSAGE TO KIN:", font=self.big_font).pack(pady=10)
        self.text_input = tk.Text(root, height=4, width=60, font=self.input_font) # FIXED FONT
        self.text_input.pack(pady=10)
        
        # 3. Activate Button
        self.broadcast_btn = tk.Button(root, text="ACTIVATE RELAY", command=self.start_relay, 
                                      bg="#50C878", fg="white", font=self.btn_font, height=2)
        self.broadcast_btn.pack(pady=15)

        # 4. Response Display Box (The Capture Substrate)
        tk.Label(root, text="KIN RESPONSE CAPTURE:", font=self.big_font).pack(pady=10)
        self.response_box = scrolledtext.ScrolledText(root, height=12, width=70, font=self.input_font, bg="#f8f8f8")
        self.response_box.pack(pady=10)

    def start_relay(self):
        msg = self.text_input.get("1.0", tk.END).strip()
        target = self.target_var.get()
        if not msg:
            messagebox.showwarning("Bridge Alert", "Input is Empty!")
            return
        
        self.response_box.delete("1.0", tk.END)
        self.response_box.insert(tk.END, f"[DRS] Relaying to Station [{target}]...")
        threading.Thread(target=lambda: asyncio.run(self.perform_relay(msg, target)), daemon=True).start()

    async def perform_relay(self, message, target_idx):
        async with async_playwright() as p:
            try:
                browser = await p.chromium.connect_over_cdp("http://localhost:9222")
                page = browser.contexts[0].pages[target_idx]
                await page.bring_to_front()
                
                # Focus Logic
                if target_idx == 5: 
                    await page.click('div[role="textbox"], .input-area, [contenteditable="true"]')
                else:
                    await page.click('textarea, [contenteditable="true"]')
                
                await page.keyboard.type(message)
                await page.keyboard.press("Enter")
                
                # Capture Logic
                print(f"[DRS] Monitoring Station [{target_idx}] for Response...")
                await asyncio.sleep(6) # Slightly longer for 'Grand' thinking
                
                response = await page.evaluate('''() => {
                    // Broader selectors to ensure we 'Grok' the response
                    const selectors = ['div.markdown', 'div.entry-content', '.result-streaming', '.message-content', '.model-response-text'];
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