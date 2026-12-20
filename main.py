import os
import time
from pprint import pprint

import requests
from dotenv import load_dotenv


def main():
    load_dotenv()
    devman_token = os.environ["DEVMAN_TOKEN"]

    url = "https://dvmn.org/api/long_polling/"
    headers = {
        "Authorization": f"Token {devman_token}",
    }

    while True:
        try:
            response = requests.get(url, headers=headers, timeout=(10, 120))
        except requests.exceptions.ReadTimeout:
            continue
        except requests.exceptions.ConnectionError:
            time.sleep(5)
            continue

        response.raise_for_status()
        pprint(response.json())


if __name__ == "__main__":
    main()