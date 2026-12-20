import logging
import os
import time

import requests
from dotenv import load_dotenv
from telegram import Bot
from telegram.error import BadRequest, NetworkError, RetryAfter


RETRY_DELAY = 5


def format_review_message(attempt):
    if attempt["is_negative"]:
        result = "Работу нужно доработать. Посмотри замечания преподавателя."
    else:
        result = "Работа принята! Можно переходить к следующему уроку."

    return (
        f"Проверили работу «{attempt['lesson_title']}»\n\n"
        f"{result}\n\n"
        f"{attempt['lesson_url']}"
    )


def send_notification(bot, chat_id, text):
    while True:
        try:
            bot.send_message(
                chat_id=chat_id,
                text=text,
                disable_web_page_preview=True,
            )
            return
        except BadRequest:
            # В python-telegram-bot 13 BadRequest наследуется от NetworkError.
            raise
        except RetryAfter as error:
            time.sleep(error.retry_after)
        except NetworkError:
            logging.warning(
                "Ошибка связи с Telegram. Повтор через %s с.", RETRY_DELAY
            )
            time.sleep(RETRY_DELAY)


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
            time.sleep(RETRY_DELAY)
            continue

        if response.status_code in (500, 502, 503, 504):
            logging.warning(
                "Devman вернул HTTP %s. Повтор через %s с.",
                response.status_code,
                RETRY_DELAY,
            )
            time.sleep(RETRY_DELAY)
            continue

        response.raise_for_status()
        data = response.json()

        if data["status"] == "timeout":
            params["timestamp"] = data["timestamp_to_request"]
        elif data["status"] == "found":
            for attempt in data["new_attempts"]:
                send_notification(bot, chat_id, format_review_message(attempt))
            params["timestamp"] = data["last_attempt_timestamp"]


if __name__ == "__main__":
    main()
