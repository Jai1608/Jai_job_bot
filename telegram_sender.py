"""
Sends formatted job digest to Telegram via bot API.
"""
import os
import requests

BOT_TOKEN = os.environ.get("JAI_JOBS_BOT_TOKEN", "")
CHAT_ID = os.environ.get("JAI_JOBS_CHAT_ID", "")

TELEGRAM_API = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

MAX_MSG_LEN = 4000  # Telegram limit is 4096, leave buffer


def send_message(text, parse_mode="HTML"):
    if not BOT_TOKEN or not CHAT_ID:
        print("[Telegram] Missing bot token or chat id in env vars.")
        return False

    payload = {
        "chat_id": CHAT_ID,
        "text": text,
        "parse_mode": parse_mode,
        "disable_web_page_preview": True,
    }
    try:
        resp = requests.post(TELEGRAM_API, data=payload, timeout=15)
        resp.raise_for_status()
        return True
    except Exception as e:
        print(f"[Telegram] Send error: {e}")
        print(f"[Telegram] Response: {getattr(e, 'response', None) and e.response.text}")
        return False


def send_long_message(text):
    """Splits message into chunks if it exceeds Telegram's length limit."""
    if len(text) <= MAX_MSG_LEN:
        return send_message(text)

    chunks = []
    current = ""
    for line in text.split("\n"):
        if len(current) + len(line) + 1 > MAX_MSG_LEN:
            chunks.append(current)
            current = line
        else:
            current += ("\n" if current else "") + line
    if current:
        chunks.append(current)

    success = True
    for chunk in chunks:
        success = send_message(chunk) and success
    return success


if __name__ == "__main__":
    send_message("🧪 Test message from Jai Jobs bot setup.")
