import requests
from django.conf import settings


def send_telegram_message(chat_id: str, text: str) -> None:
    if not chat_id or not settings.TELEGRAM_BOT_TOKEN:
        return

    url = f"https://api.telegram.org/{settings.TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text,
    }
    requests.post(url, data=payload, timeout=10)
