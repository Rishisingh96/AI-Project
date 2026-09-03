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

    try:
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
        
    except requests.exceptions.ConnectionError:
        print("\nERROR: API server not running. Start API server with: uvicorn api.main:app --reload --host 127.0.0.1 --port 8000")
        print("Profile data extracted but not saved to API. Browser will continue monitoring.")
        return None
        
    except requests.exceptions.HTTPError as e:
        print(f"\nERROR: API returned error: {e}")
        print("Profile data extracted but not saved to API. Browser will continue monitoring.")
        return None
        
    except Exception as e:
        print(f"\nERROR: Unexpected error sending to API: {e}")
        print("Profile data extracted but not saved to API. Browser will continue monitoring.")
        return None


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
                    "Login failed. Browser will remain open for manual login."
                )

                # Don't close browser - let user try manually
                print("Please login manually in the browser. Monitoring will continue...")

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
            "\nMonitoring started... (Press Ctrl+C to stop)"
        )

        max_relogin_attempts = 3

        try:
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

                    # Automatic re-login
                    print("Attempting automatic re-login...")

                    for attempt in range(max_relogin_attempts):
                        print(f"Re-login attempt {attempt + 1}/{max_relogin_attempts}")

                        login_success = ssc_login(
                            page,
                            LOGIN_USERNAME,
                            LOGIN_PASSWORD
                        )

                        if login_success:
                            print("Re-login successful!")
                            
                            # Re-extract profile after re-login
                            profile = extract_profile(page)
                            send_profile_to_api(profile)
                            
                            break
                        else:
                            print(f"Re-login attempt {attempt + 1} failed.")
                            
                            if attempt < max_relogin_attempts - 1:
                                page.wait_for_timeout(5000)
                    else:
                        print("Max re-login attempts reached. Browser will remain open. Please login manually.")
                        # Don't break - keep monitoring for manual login

                print(
                    "Session active."
                )
                
        except KeyboardInterrupt:
            print("\nMonitoring stopped by user. Browser will remain open.")
            print("Close the browser window manually when done.")
            
            # Keep browser open - don't close context
            return


if __name__ == "__main__":
    main()