import os
import requests
from dotenv import load_dotenv

load_dotenv()

class TelegramMessenger:
    def __init__(self):
        self.token = os.getenv("TELEGRAM_BOT_TOKEN")
        self.chat_id = os.getenv("TELEGRAM_CHAT_ID")
        self.api_url = f"https://api.telegram.org/bot{self.token}/sendMessage"

    def send_message(self, text: str):
        if not self.token or not self.chat_id:
            print("Telegram credentials missing. Skipping notification.")
            return

        payload = {
            "chat_id": self.chat_id,
            "text": text,
            "parse_mode": "Markdown"
        }
        try:
            response = requests.post(self.api_url, json=payload)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Failed to send Telegram message: {e}")
            return None

if __name__ == "__main__":
    messenger = TelegramMessenger()
    # messenger.send_message("Bot initialized! 🚀")
