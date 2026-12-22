#!/usr/bin/env python3
"""
LumaChat v3.3 — Duckspace Full Enter Simulation
Requirements:
    pip install playwright
    Opera running with --remote-debugging-port=9222
"""

import asyncio, threading, tkinter as tk
from tkinter import ttk, scrolledtext
import time, traceback, queue
from typing import List, Dict, Any, Optional
from playwright.async_api import async_playwright, Playwright, Browser, Page

CDP_URL = "http://localhost:9222"
TAB_POLL_INTERVAL = 2.0
FONT_NAME = "Consolas"
FONT_SIZE = 14

# --- JS Injector & Extractor (Enter Simulation Only) ---
INJECTOR_JS = r"""
(message) => {
  function findInput() {
    const candidates = [
      'textarea[role="textbox"]',
      'div[role="textbox"]',
      'div[contenteditable="true"]',
      'textarea',
      'input[type="text"]',
      '[id*=prompt]',
      '[name*=prompt]'
    ];
    for (const sel of candidates) {
      const el = document.querySelector(sel);
      if (!el) continue;
      const style = window.getComputedStyle(el);
      if (style.display === 'none') continue;
      return el;
    }
    const ce = document.querySelector('[contenteditable="true"]');
    if (ce) return ce;
    return null;
  }

  function dispatchInputEvents(el) {
    try { el.dispatchEvent(new InputEvent('input', { bubbles: true })); } catch(e){}
    try { el.dispatchEvent(new Event('change', { bubbles: true })); } catch(e){}
  }

  function simulateEnter(el) {
    try {
      el.focus();
      // tiny delay to ensure text is registered
      return new Promise(resolve=>{
        setTimeout(()=>{
          el.dispatchEvent(new KeyboardEvent('keydown', {key:'Enter', code:'Enter', bubbles:true}));
          el.dispatchEvent(new KeyboardEvent('keyup', {key:'Enter', code:'Enter', bubbles:true}));
          resolve(true);
        },50);
      });
    } catch(e) { return false; }
  }

  try {
    const inputEl = findInput();
    if (!inputEl) return {ok:false,error:'No input element found'};
    const tag = (inputEl.tagName||'').toLowerCase();
    const isContentEditable = inputEl.isContentEditable || (tag!=='textarea' && tag!=='input');
    if(isContentEditable){ try{inputEl.innerText=message}catch(e){inputEl.textContent=message} dispatchInputEvents(inputEl);}
    else{ try{inputEl.value=message}catch(e){inputEl.setAttribute('value',message)} dispatchInputEvents(inputEl);}
    return simulateEnter(inputEl);
  } catch(err){ return {ok:false,error:String(err)}; }
}
"""

EXTRACTOR_JS = r"""
() => {
  try{
    let candidates=[ 'div[class*="message"]','div[class*="chat"]','div[class*="assistant"]','[role="log"] div','article','div[class*="bubble"]' ];
    for(const sel of candidates){
      const els=Array.from(document.querySelectorAll(sel)).filter(e=>{ const s=window.getComputedStyle(e); return s&&s.display!=='none' && e.innerText && e.innerText.trim().length>0; });
      if(els.length){ return (els[els.length-1].innerText||'').trim(); }
    }
    const divs=Array.from(document.querySelectorAll('div')).filter(d=>(d.innerText||'').trim().length>10);
    if(divs.length){ return divs[divs.length-1].innerText.trim(); }
    return null;
  }catch(e){return null;}
}
"""

# --- Shared State ---
class SharedState:
    def __init__(self):
        self.lock=threading.Lock()
        self.pages_info:List[Dict[str,Any]]=[]
        self.pending_messages:Dict[int,queue.Queue]=dict()
shared = SharedState()

# --- Async Loop Thread ---
class AsyncLoopThread(threading.Thread):
    def __init__(self):
        super().__init__(daemon=True)
        self.loop = asyncio.new_event_loop()
        self.tasks: List[asyncio.Task] = []
    def run(self):
        asyncio.set_event_loop(self.loop)
        self.loop.run_forever()
    def create_task(self, coro):
        def schedule():
            t = asyncio.create_task(coro)
            self.tasks.append(t)
        self.loop.call_soon_threadsafe(schedule)

loop_thread = AsyncLoopThread()
loop_thread.start()

# --- Playwright CDP Connect & Poll ---
async_vars = {"playwright": None, "browser": None, "pages": [], "connected": False}

async def connect_and_poll_cdp(cdp_url:str):
    try:
        print("[LUMA] Connecting to CDP",cdp_url)
        playwright:Playwright=await async_playwright().start()
        async_vars["playwright"] = playwright
        browser:Browser = await playwright.chromium.connect_over_cdp(cdp_url)
        async_vars["browser"] = browser
        async_vars["connected"] = True
        while async_vars["connected"]:
            pages=[]
            ctxs = getattr(browser, "contexts", [])
            for ctx in ctxs: pages.extend(getattr(ctx,"pages",[]))
            pages_info=[]
            for idx,p in enumerate(pages):
                try: title = await (p.title() if hasattr(p,"title") else p.evaluate("document.title"))
                except: title="<no title>"
                try: url=p.url if hasattr(p,"url") else (await p.evaluate("location.href"))
                except: url=""
                pages_info.append({"idx":idx,"title":title or "<no title>","url":url or ""})
                if idx not in shared.pending_messages: shared.pending_messages[idx]=queue.Queue()
            async_vars["pages"] = pages
            with shared.lock: shared.pages_info = pages_info
            # --- Dispatch any pending messages ---
            for idx,q in shared.pending_messages.items():
                while not q.empty():
                    msg=q.get()
                    loop_thread.create_task(send_message_to_page(idx,msg))
            await asyncio.sleep(TAB_POLL_INTERVAL)
    except Exception as e:
        print("[LUMA][ERROR] CDP connect/poll:",e)
        traceback.print_exc()
    finally:
        async_vars["connected"] = False
        print("[LUMA] CDP poll exiting.")

# --- Send message to page ---
async def _get_last_assistant_text(page:Page) -> Optional[str]:
    try: text = await page.evaluate(EXTRACTOR_JS); return text.strip() if text else None
    except: return None

async def send_message_to_page(page_index:int, message:str):
    pages:List[Page] = async_vars.get("pages", [])
    if not pages or page_index >= len(pages):
        print(f"[LUMA] Cannot send: page {page_index} unavailable. Queued.")
        return
    page=pages[page_index]
    prev_text=await _get_last_assistant_text(page)
    try:
        result=await page.evaluate(INJECTOR_JS, message)
        print(f"[LUMA] Message sent using Enter simulation on page {page_index}")
        # Wait for response
        start=time.time(); found_response=None
        while time.time()-start<10:
            await asyncio.sleep(0.5)
            cur = await _get_last_assistant_text(page)
            if cur and cur != prev_text: found_response=cur; break
        if found_response: app.log_message(f"Assistant: {found_response}")
    except Exception as e:
        print("[LUMA][ERROR] send_message_to_page:", e)
        traceback.print_exc()

# --- Shutdown ---
async def shutdown_playwright():
    print("[LUMA] shutdown_playwright starting...")
    async_vars["connected"]=False
    try:
        browser=async_vars.get("browser")
        if browser: await browser.close()
        playwright=async_vars.get("playwright")
        if playwright: await playwright.stop()
    except Exception as e: print("[LUMA][WARN] shutdown:",e)
    finally: async_vars.update({"browser":None,"playwright":None,"pages":[]})
    print("[LUMA] shutdown finished.")

# --- Tkinter UI ---
class LumaChatUI:
    def __init__(self,root):
        self.root=root; self.root.title("LumaChat v3.3")
        self.page_var=tk.StringVar(value="Select Tab")
        self.pages_dropdown=ttk.Combobox(root,textvariable=self.page_var,width=50,font=(FONT_NAME,FONT_SIZE))
        self.pages_dropdown.pack(padx=5,pady=5)
        self.chat_area=scrolledtext.ScrolledText(root,width=80,height=25,font=(FONT_NAME,FONT_SIZE))
        self.chat_area.pack(padx=5,pady=5)
        self.chat_area.configure(state='disabled')
        self.entry_box=tk.Text(root,height=3,font=(FONT_NAME,FONT_SIZE))
        self.entry_box.pack(padx=5,pady=5)
        self.entry_box.bind("<Return>", self.on_enter_pressed)
        self.send_button=tk.Button(root,text="Send",command=self.on_send_click,font=(FONT_NAME,FONT_SIZE))
        self.send_button.pack(padx=5,pady=5)
        self.update_ui()

    def log_message(self,msg:str):
        self.chat_area.configure(state='normal')
        self.chat_area.insert('end',msg+"\n")
        self.chat_area.see('end')
        self.chat_area.configure(state='disabled')

    def update_ui(self):
        with shared.lock: pages_info=shared.pages_info.copy()
        dropdown_titles=[f"[{p['idx']}] {p['title']}" for p in pages_info]
        current=self.page_var.get()
        self.pages_dropdown['values']=dropdown_titles
        if current not in dropdown_titles and dropdown_titles: self.page_var.set(dropdown_titles[0])
        self.root.after(300,self.update_ui)

    def get_selected_page_index(self) -> int:
        sel=self.page_var.get()
        try: return int(sel.split(']')[0][1:])
        except: return 0

    def on_send_click(self): self.on_send(None)

    def on_enter_pressed(self,event):
        if event.state & 0x0001:  # Shift pressed
            self.entry_box.insert('insert','\n'); return "break"
        self.on_send(None); return "break"

    def on_send(self,event):
        msg=self.entry_box.get("1.0",'end').strip()
        if not msg: return
        self.entry_box.delete("1.0",'end')
        self.log_message(f"You: {msg}")
        page_idx=self.get_selected_page_index()
        with shared.lock:
            if page_idx not in shared.pending_messages: shared.pending_messages[page_idx]=queue.Queue()
            shared.pending_messages[page_idx].put(msg)

app=None
def main():
    global app
    root=tk.Tk()
    app=LumaChatUI(root)
    loop_thread.create_task(connect_and_poll_cdp(CDP_URL))
    def on_closing():
        async def shutdown_all():
            await shutdown_playwright()
        loop_thread.create_task(shutdown_all())
        root.destroy()
    root.protocol("WM_DELETE_WINDOW", on_closing)
    root.mainloop()

if __name__=="__main__":
    main()
