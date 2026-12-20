import os
import time

import requests
from dotenv import load_dotenv
from telegram import Bot


def main():
    load_dotenv()
    devman_token = os.environ["DEVMAN_TOKEN"]
    telegram_token = os.environ["TELEGRAM_BOT_TOKEN"]
    chat_id = os.environ["TELEGRAM_CHAT_ID"]

    bot = Bot(token=telegram_token)

    url = "https://dvmn.org/api/long_polling/"
    headers = {
        "Authorization": f"Token {devman_token}",
    }
    params = {}

    while True:
        try:
            response = requests.get(
                url,
                headers=headers,
                params=params,
                timeout=(10, 120),
            )
        except requests.exceptions.ReadTimeout:
            continue
        except requests.exceptions.ConnectionError:
            time.sleep(5)
            continue

        response.raise_for_status()
        data = response.json()

        if data["status"] == "timeout":
            params["timestamp"] = data["timestamp_to_request"]
        elif data["status"] == "found":
            for _ in data["new_attempts"]:
                bot.send_message(
                    chat_id=chat_id,
                    text="Преподаватель проверил работу!",
                )
            params["timestamp"] = data["last_attempt_timestamp"]


if __name__ == "__main__":
    main()