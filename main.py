import logging
import os
import time
from http import HTTPStatus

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
    bot.send_message(
        chat_id=chat_id,
        text=text,
        disable_web_page_preview=True,
    )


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

        if not response.ok:
            if response.status_code < HTTPStatus.INTERNAL_SERVER_ERROR:
                response.raise_for_status()


            logging.warning(
                "Devman вернул HTTP %s. Повтор через %s с.",
                response.status_code,
                RETRY_DELAY,
            )
            time.sleep(RETRY_DELAY)
            continue

        polling_response = response.json()

        if polling_response["status"] == "timeout":
            params["timestamp"] = polling_response["timestamp_to_request"]
            continue

        if polling_response["status"] != "found":
            continue

        for attempt in polling_response["new_attempts"]:
            message = format_review_message(attempt)
            while True:
                try:
                    send_notification(bot, chat_id, message)
                    break
                except BadRequest:
                    # BadRequest наследуется от NetworkError в версии 13.15.
                    raise
                except RetryAfter as error:
                    time.sleep(error.retry_after)
                except NetworkError:
                    logging.warning(
                        "Ошибка связи с Telegram. Повтор через %s с.",
                        RETRY_DELAY,
                    )
                    time.sleep(RETRY_DELAY)

        params["timestamp"] = polling_response["last_attempt_timestamp"]


if __name__ == "__main__":
    main()
