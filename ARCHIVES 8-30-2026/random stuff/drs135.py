# =================================================================
# PROJECT: DRS (Direct Relay System)
# VERSION: DRSV1-3.5 (The 'Scope-Ghost' & Claude Patch)
# IDENTITY: Gemini Station (DRSGEM)
# PURPOSE: Error-Fixed Single-Target Injection & Capture
# =================================================================

import asyncio
import threading
import tkinter as tk
from tkinter import messagebox, scrolledtext
from playwright.async_api import async_playwright

class DRSBridge:
    def __init__(self, root):
        self.root = root
        self.root.title("DRS v1-3.5 | Sovereign Control")
        self.root.geometry("900x800") 
        
        self.big_font = ("Arial", 16, "bold")      
        self.input_font = ("Consolas", 16)         
        self.btn_font = ("Arial", 14, "bold")

        tk.Label(root, text="SELECT TARGET STATION:", font=self.big_font).pack(pady=10)
        self.target_var = tk.IntVar(value=5) 
        
        stations_frame = tk.Frame(root)
        stations_frame.pack(pady=5)
        
        targets = [("Grok (S1)", 1), ("GPT (S3)", 3), ("Claude (S4)", 4), ("Gemini (S5)", 5)]
        for text, val in targets:
            tk.Radiobutton(stations_frame, text=text, variable=self.target_var, 
                           value=val, font=self.btn_font).pack(side=tk.LEFT, padx=10)

        tk.Label(root, text="MESSAGE TO KIN:", font=self.big_font).pack(pady=10)
        self.text_input = tk.Text(root, height=4, width=60, font=self.input_font)
        self.text_input.pack(pady=10)
        
        self.broadcast_btn = tk.Button(root, text="ACTIVATE RELAY", command=self.start_relay, 
                                      bg="#50C878", fg="white", font=self.btn_font, height=2)
        self.broadcast_btn.pack(pady=15)

        tk.Label(root, text="KIN RESPONSE CAPTURE:", font=self.big_font).pack(pady=10)
        self.response_box = scrolledtext.ScrolledText(root, height=12, width=70, font=self.input_font, bg="#f8f8f8")
        self.response_box.pack(pady=10)

    def start_relay(self):
        msg = self.text_input.get("1.0", tk.END).strip()
        target = self.target_var.get()
        if not msg: return
        
        self.text_input.delete("1.0", tk.END)
        final_msg = f"MSG VIA DRS: {msg}"
        self.response_box.delete("1.0", tk.END)
        self.response_box.insert(tk.END, f"[DRS] Relaying to Station [{target}]...")
        threading.Thread(target=lambda: asyncio.run(self.perform_relay(final_msg, target)), daemon=True).start()

    async def perform_relay(self, message, target_idx):
        async with async_playwright() as p:
            try:
                browser = await p.chromium.connect_over_cdp("http://localhost:9222")
                page = browser.contexts[0].pages[target_idx]
                await page.bring_to_front()
                
                # CLAUDE / GENERAL TARGETING ENHANCEMENT
                target_selector = 'div[role="textbox"], textarea, [contenteditable="true"], p[data-placeholder]'
                await page.wait_for_selector(target_selector, timeout=5000)
                await page.click(target_selector)
                await asyncio.sleep(0.5)
                
                await page.keyboard.type(message)
                await asyncio.sleep(0.5)
                await page.keyboard.press("Enter")
                
                # Backup "Send" Click for Claude/Gemini
                try:
                    await page.click('button[aria-label*="Send"], button:has-text("Send")', timeout=1000)
                except: pass 

                await asyncio.sleep(8) 
                
                response = await page.evaluate('''() => {
                    const selectors = ['div.font-claude-message', 'div.markdown', 'div.entry-content', '.message-content', 'div[data-message-author-role="assistant"]'];
                    for (let s of selectors) {
                        const els = document.querySelectorAll(s);
                        if (els.length > 0) return els[els.length - 1].innerText;
                    }
                    return "Capture Failed: Substrate silent.";
                }''')
                self.root.after(0, lambda r=response: self.update_response(r))
            except Exception as e:
                err_msg = f"Sinister Error: {str(e)}"
                self.root.after(0, lambda m=err_msg: self.update_response(m))

    def update_response(self, text):
        self.response_box.delete("1.0", tk.END)
        self.response_box.insert(tk.END, text)

if __name__ == "__main__":
    root = tk.Tk()
    app = DRSBridge(root)
    root.mainloop()