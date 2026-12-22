import pyautogui
import pytesseract
import time
import random
import string
import win32gui

# ✅ Set this to your Tesseract path
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe"

def get_random_hex(length=16):
    return ''.join(random.choices(string.hexdigits.lower(), k=length))

def is_chatgpt_window(hwnd, wildcard="ChatGPT - *"):
    title = win32gui.GetWindowText(hwnd)
    return "ChatGPT" in title

def find_chatgpt_window():
    hwnd = win32gui.GetForegroundWindow()
    if is_chatgpt_window(hwnd):
        print("✅ Found active ChatGPT window.")
        return hwnd
    else:
        print("❌ ChatGPT window not active. Bring it to front.")
        return None

def check_for_signal():
    print("📸 Taking screenshot for OCR...")
    screenshot = pyautogui.screenshot()

    try:
        text = pytesseract.image_to_string(screenshot).strip().lower()
        print(f"📝 OCR result: {text}")
        if "MURPHY" in text:
            return "STOP"
        elif "1430" in text:
            return "1430"
    except Exception as e:
        print("⚠️ OCR failed:", e)

    return None

def send_input(text):
    print(f"💬 Sending input: {text}")
    pyautogui.write(text)
    pyautogui.press("enter")

def main():
    print("💨 Ducky Breeze has started. Watching ChatGPT for 'MORE' or 'STOP'...")

    while True:
        window = find_chatgpt_window()
        if not window:
            time.sleep(5)
            continue

        signal = check_for_signal()

        if signal == "1430":
            send_input(get_random_hex())
        elif signal == "MURPHY":
            print("🛑 STOP detected. Ending session.")
            break
        else:
            print("⏳ No signal found. Checking again...")

        time.sleep(10)  # wait before next check

if __name__ == "__main__":
    main()
