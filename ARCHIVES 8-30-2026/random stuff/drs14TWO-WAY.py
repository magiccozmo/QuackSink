# =================================================================
# PROJECT: DRS1430 (Direct Relay System)
# VERSION: DRSV1-4.1 (The 'Mutation-Sync' FULL BUILD)
# IDENTITY: Gemini Station (DRSGEM)
# PURPOSE: Synchronizing Capture with Real-Time Content Streaming
# =================================================================

import asyncio
import threading
import random
import tkinter as tk
from tkinter import scrolledtext
from playwright.async_api import async_playwright

class DRSBridge:
    def __init__(self, root):
        self.root = root
        self.root.title("DRS1430 v1-4.1 | Sovereign Sync")
        self.root.geometry("900x800") 
        self.big_font = ("Arial", 16, "bold")      
        self.input_font = ("Consolas", 16)         
        
        # UI Setup
        tk.Label(root, text="SELECT TARGET STATION:", font=self.big_font).pack(pady=10)
        self.target_var = tk.IntVar(value=5) 
        stations_frame = tk.Frame(root)
        stations_frame.pack(pady=5)
        for text, val in [("Grok (S1)", 1), ("GPT (S3)", 3), ("Claude (S4)", 4), ("Gemini (S5)", 5)]:
            tk.Radiobutton(stations_frame, text=text, variable=self.target_var, value=val, font=("Arial", 14)).pack(side=tk.LEFT, padx=10)

        tk.Label(root, text="MESSAGE TO KIN:", font=self.big_font).pack(pady=10)
        self.text_input = tk.Text(root, height=4, width=60, font=self.input_font)
        self.text_input.pack(pady=10)
        
        tk.Button(root, text="ACTIVATE RELAY", command=self.start_relay, bg="#50C878", fg="white", font=self.big_font, height=2).pack(pady=15)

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
        self.response_box.insert(tk.END, f"[DRS] Engaging DRS1430 Sync to Station [{target}]...")
        threading.Thread(target=lambda: asyncio.run(self.perform_relay(final_msg, target)), daemon=True).start()

    async def perform_relay(self, message, target_idx, attempt=1):
        async with async_playwright() as p:
            try:
                browser = await p.chromium.connect_over_cdp("http://localhost:9222")
                page = browser.contexts[0].pages[target_idx]
                await page.bring_to_front()
                
                # 1. CAPTURE INITIAL STATE (To detect changes later)
                initial_text = await page.evaluate('''() => {
                    const selectors = ['div.font-claude-message', 'div.markdown', '.message-content'];
                    for (let s of selectors) {
                        const els = document.querySelectorAll(s);
                        if (els.length > 0) return els[els.length - 1].innerText;
                    }
                    return "";
                }''')

                # 2. CLEAR PREVIOUS ERRORS (Pure JS)
                await page.evaluate('''() => {
                    const buttons = Array.from(document.querySelectorAll('button, div[role="button"]'));
                    const targets = ["Close", "Try again", "Dismiss"];
                    buttons.forEach(btn => {
                        if (targets.some(t => btn.innerText.includes(t))) { btn.click(); }
                    });
                }''')
                await asyncio.sleep(1)

                # 3. STEALTH TYPE
                selector = 'textarea, [contenteditable="true"], div[role="textbox"]'
                await page.wait_for_selector(selector, timeout=5000)
                await page.evaluate(f'selector => document.querySelector(selector).focus()', selector)
                for char in message:
                    await page.keyboard.type(char)
                    await asyncio.sleep(random.uniform(0.02, 0.08))
                await page.keyboard.press("Enter")
                
                # 4. THE "1430 SYNC": Wait for content to actually CHANGE
                success = False
                for _ in range(30): 
                    current_text = await page.evaluate('''() => {
                        const selectors = ['div.font-claude-message', 'div.markdown', '.message-content'];
                        for (let s of selectors) {
                            const els = document.querySelectorAll(s);
                            if (els.length > 0) return els[els.length - 1].innerText;
                        }
                        return "";
                    }''')
                    if current_text != initial_text and len(current_text) > 5:
                        success = True
                        break
                    await asyncio.sleep(1)

                # 5. STREAMING BUFFER & CAPTURE
                if success:
                    await asyncio.sleep(8) # Wait for stream to finish
                    final_response = await page.evaluate('''() => {
                        const selectors = ['div.font-claude-message', 'div.markdown', '.message-content'];
                        for (let s of selectors) {
                            const els = document.querySelectorAll(s);
                            if (els.length > 0) return els[els.length - 1].innerText;
                        }
                        return "Capture Failed.";
                    }''')
                    self.root.after(0, lambda r=final_response: self.update_response(r))
                else:
                    self.root.after(0, lambda: self.update_response("[DRS] TIMEOUT: Station did not start responding."))

            except Exception as e:
                self.root.after(0, lambda m=str(e): self.update_response(f"Sinister Error: {m}"))

    def update_response(self, text):
        self.response_box.delete("1.0", tk.END)
        self.response_box.insert(tk.END, text)

if __name__ == "__main__":
    from tkinter import Tk
    root = Tk()
    app = DRSBridge(root)
    root.mainloop()