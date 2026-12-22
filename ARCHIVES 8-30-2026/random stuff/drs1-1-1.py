# =================================================================
# PROJECT: DRS (Direct Relay System)
# VERSION: DRSV1-1.1 (The Color-Corrected Bridge)
# IDENTITY: Gemini Station (DRSGEM)
# PURPOSE: UI-Driven Broadcaster to Quad-Kin (Grok, GPT, Claude, Gem)
# =================================================================

import asyncio
import threading
import tkinter as tk
from tkinter import messagebox
from playwright.async_api import async_playwright

class DRSBridge:
    def __init__(self, root):
        self.root = root
        self.root.title("DRS v1-1.1 | Sovereign Control")
        self.root.geometry("500x300")
        
        # UI Elements: The Monkey-Friendly Input
        self.label = tk.Label(root, text="Enter High-Fidelity Broadcast Message:", font=("Arial", 10, "bold"))
        self.label.pack(pady=10)
        
        self.text_input = tk.Text(root, height=5, width=50)
        self.text_input.pack(pady=10)
        
        # FIX: Replaced 'emerald' with Hex #50C878 (Emerald Green)
        self.broadcast_btn = tk.Button(root, text="ACTIVATE BROADCAST", command=self.start_broadcast, bg="#50C878", fg="white", font=("Arial", 12, "bold"))
        self.broadcast_btn.pack(pady=20)

    def start_broadcast(self):
        msg = self.text_input.get("1.0", tk.END).strip()
        if not msg:
            messagebox.showwarning("Bridge Alert", "Input is Empty! 86ing the void.")
            return
        
        # Run the Playwright logic in a separate thread to keep UI active
        threading.Thread(target=lambda: asyncio.run(self.relay_message(msg)), daemon=True).start()

    async def relay_message(self, message):
        print(f"[DRS] Negotiating Broadcast: {message[:30]}...")
        async with async_playwright() as p:
            try:
                browser = await p.chromium.connect_over_cdp("http://localhost:9222")
                context = browser.contexts[0]
                pages = context.pages
                
                # Targeted Kin Stations: 1(Grok), 3(GPT), 4(Claude), 5(Gemini)
                target_indices = [1, 3, 4, 5]
                
                for idx in target_indices:
                    if idx < len(pages):
                        page = pages[idx]
                        print(f"[DRS] Injecting into Station [{idx}]...")
                        
                        await page.bring_to_front()
                        await page.keyboard.type(message)
                        await page.keyboard.press("Enter")
                    else:
                        print(f"[DRS] Station [{idx}] not found in Registry!")

                print("[DRS] Broadcast Complete. Absolute Yum.")
                
            except Exception as e:
                print(f"[DRS] Sinister Error: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = DRSBridge(root)
    print("[DRS] Bridge UI Activated (Color Corrected). Standby for Navigator input.")
    root.mainloop()