import json
import os
import urllib.parse
import urllib.request


def telegram(text: str) -> bool:
    """Envia mensagem se TELEGRAM_BOT_TOKEN e TELEGRAM_CHAT_ID estiverem no ambiente."""
    tok, chat = os.getenv("TELEGRAM_BOT_TOKEN"), os.getenv("TELEGRAM_CHAT_ID")
    if not tok or not chat:
        return False
    data = urllib.parse.urlencode({"chat_id": chat, "text": text[:3900], "disable_web_page_preview": "true"}).encode()
    urllib.request.urlopen(f"https://api.telegram.org/bot{tok}/sendMessage", data=data, timeout=20)
    return True
