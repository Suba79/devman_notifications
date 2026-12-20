import os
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
        response = requests.get(url, headers=headers, timeout=(10, 120))
        response.raise_for_status()
        pprint(response.json())


if __name__ == "__main__":
    main()