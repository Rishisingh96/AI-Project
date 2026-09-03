import os
from pathlib import Path

import requests

from dotenv import load_dotenv
from playwright.sync_api import sync_playwright

from bot.login import (
    is_logged_in,
    ssc_login
)

from bot.profile_scraper import (
    extract_profile
)


SESSION_FILE = Path(
    "data/ssc_session"
)

API_URL = (
    "http://127.0.0.1:8000/api/profile"
)


load_dotenv(
    "config/.env"
)


LOGIN_USERNAME = os.getenv(
    "LOGIN_EMAIL"
)

LOGIN_PASSWORD = os.getenv(
    "LOGIN_PASSWORD"
)


def send_profile_to_api(
    profile: dict
):

    response = requests.post(
        API_URL,
        json=profile,
        timeout=30
    )

    response.raise_for_status()

    result = response.json()

    print(
        "\nAPI Response:"
    )

    print(result)

    return result


def main():

    SESSION_FILE.mkdir(
        parents=True,
        exist_ok=True
    )

    with sync_playwright() as p:

        context = (
            p.chromium
            .launch_persistent_context(
                user_data_dir=str(
                    SESSION_FILE
                ),
                headless=False
            )
        )

        page = (
            context.pages[0]
            if context.pages
            else context.new_page()
        )

        # --------------------------------
        # 1. Open SSC
        # --------------------------------

        page.goto(
            "https://ssc.gov.in/",
            wait_until="domcontentloaded"
        )

        print(
            "SSC opened"
        )

        page.wait_for_timeout(
            3000
        )

        # --------------------------------
        # 2. Check Login
        # --------------------------------

        if is_logged_in(page):

            print(
                "Already logged in."
            )

        else:

            print(
                "Not logged in."
            )

            login_success = ssc_login(
                page,
                LOGIN_USERNAME,
                LOGIN_PASSWORD
            )

            if not login_success:

                print(
                    "Login failed."
                )

                context.close()

                return

            print(
                "Login successful."
            )

        # --------------------------------
        # 3. Extract Profile
        # --------------------------------

        profile = extract_profile(
            page
        )

        # --------------------------------
        # 4. Send to API
        # --------------------------------

        send_profile_to_api(
            profile
        )

        # --------------------------------
        # 5. Monitoring
        # --------------------------------

        print(
            "\nMonitoring started..."
        )

        while True:

            page.wait_for_timeout(
                60_000
            )

            print(
                "Checking SSC session..."
            )

            if not is_logged_in(page):

                print(
                    "Session expired/logged out."
                )

                # Yahan future me
                # re-login handling karenge.

                break

            print(
                "Session active."
            )

        context.close()


if __name__ == "__main__":
    main()