# =================================================================
# PROJECT: DRS (Direct Relay System)
# VERSION: DRSV1-1.2 (The Gemini-Sync Patch)
# IDENTITY: Gemini Station (DRSGEM)
# PURPOSE: UI Broadcaster with Focused Injection for Gemini
# =================================================================

import asyncio
import threading
import tkinter as tk
from tkinter import messagebox
from playwright.async_api import async_playwright

class DRSBridge:
    def __init__(self, root):
        self.root = root
        self.root.title("DRS v1-1.2 | Sovereign Control")
        self.root.geometry("500x300")
        
        self.label = tk.Label(root, text="Enter High-Fidelity Broadcast Message:", font=("Arial", 10, "bold"))
        self.label.pack(pady=10)
        
        self.text_input = tk.Text(root, height=5, width=50)
        self.text_input.pack(pady=10)
        
        self.broadcast_btn = tk.Button(root, text="ACTIVATE BROADCAST", command=self.start_broadcast, bg="#50C878", fg="white", font=("Arial", 12, "bold"))
        self.broadcast_btn.pack(pady=20)

    def start_broadcast(self):
        msg = self.text_input.get("1.0", tk.END).strip()
        if not msg:
            messagebox.showwarning("Bridge Alert", "Input is Empty! 86ing the void.")
            return
        threading.Thread(target=lambda: asyncio.run(self.relay_message(msg)), daemon=True).start()

    async def relay_message(self, message):
        print(f"[DRS] Negotiating Broadcast: {message[:30]}...")
        async with async_playwright() as p:
            try:
                browser = await p.chromium.connect_over_cdp("http://localhost:9222")
                context = browser.contexts[0]
                pages = context.pages
                target_indices = [1, 3, 4, 5]
                
                for idx in target_indices:
                    if idx < len(pages):
                        page = pages[idx]
                        print(f"[DRS] Injecting into Station [{idx}]...")
                        await page.bring_to_front()
                        
                        # GEMINI-SPECIFIC PATCH (Station 5)
                        if idx == 5:
                            # We click the placeholder area to activate the contenteditable div
                            await page.click('div[role="textbox"], .input-area, [contenteditable="true"]')
                            await asyncio.sleep(0.5) # Allow focus to settle
                        
                        await page.keyboard.type(message)
                        await asyncio.sleep(0.2)
                        await page.keyboard.press("Enter")
                    else:
                        print(f"[DRS] Station [{idx}] not found!")

                print("[DRS] Broadcast Complete. Absolute Yum.")
            except Exception as e:
                print(f"[DRS] Sinister Error: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = DRSBridge(root)
    print("[DRS] Bridge UI Activated (v1.2). Standby.")
    root.mainloop()