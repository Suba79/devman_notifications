import os
from pprint import pprint

import requests
from dotenv import load_dotenv


def main():
    load_dotenv()
    devman_token = os.environ["DEVMAN_TOKEN"]

    url = "https://dvmn.org/api/user_reviews/"
    headers = {
        "Authorization": f"Token {devman_token}",
    }

    response = requests.get(url, headers=headers, timeout=10)
    response.raise_for_status()

    pprint(response.json())


if __name__ == "__main__":
    main()