from pathlib import Path

from playwright.sync_api import Page


def is_logged_in(page: Page) -> bool:
    """
    Check whether SSC user is already logged in.
    """

    current_url = page.url

    print(f"Current URL: {current_url}")

    # Dashboard URL means authenticated
    if "/candidate-portal/dashboard" in current_url:
        print("User is already logged in.")
        return True

    # Login page means not authenticated
    if "/login" in current_url:
        print("User is NOT logged in.")
        return False

    # Check dashboard-specific text
    dashboard_text = page.get_by_text(
        "Candidate Dashboard",
        exact=False
    )

    if dashboard_text.count() > 0:
        print("User is already logged in.")
        return True

    print("Login status could not be confirmed.")

    return False


def ssc_login(
    page: Page,
    username: str,
    password: str
):

    # --------------------------------
    # 1. Open SSC
    # --------------------------------

    page.goto(
        "https://ssc.gov.in/",
        wait_until="domcontentloaded"
    )

    print("SSC website opened")

    # --------------------------------
    # 2. Login / Register
    # --------------------------------

    page.get_by_text(
        "Login or Register",
        exact=True
    ).click()

    print("Login / Register clicked")

    # --------------------------------
    # 3. Candidate
    # --------------------------------

    page.get_by_text(
        "Candidate",
        exact=True
    ).click()

    print("Candidate selected")

    page.wait_for_timeout(2000)

    # --------------------------------
    # 4. Username
    # --------------------------------

    username_input = page.locator(
        "input[placeholder*='Registration']"
    )

    if username_input.count() > 0:

        username_input.first.fill(username)

        print("Username filled")

    else:

        print("Username field not found")

        return False

    # --------------------------------
    # 5. Password
    # --------------------------------

    password_input = page.locator(
        "input[type='password']"
    )

    if password_input.count() > 0:

        password_input.first.fill(password)

        print("Password filled")

    else:

        print("Password field not found")

        return False

    # --------------------------------
    # 6. CAPTCHA Screenshot
    # --------------------------------

    captcha_dir = Path(
        "data/captcha"
    )

    captcha_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    screenshot_path = (
        captcha_dir / "ssc_login.png"
    )

    page.screenshot(
        path=str(screenshot_path),
        full_page=True
    )

    print(
        f"Screenshot saved: {screenshot_path}"
    )

    # --------------------------------
    # 7. Human CAPTCHA
    # --------------------------------

    captcha_value = input(
        "Enter CAPTCHA manually: "
    )

    captcha_input = page.locator(
        "input[placeholder*='Captcha'], "
        "input[placeholder*='CAPTCHA'], "
        "input[name*='captcha' i]"
    )

    if captcha_input.count() == 0:

        print("CAPTCHA input not found")

        return False

    captcha_input.first.fill(
        captcha_value
    )

    print("CAPTCHA filled")

    # --------------------------------
    # 8. Actual Candidate Login Button
    # --------------------------------

    login_button = page.locator(
        "button:visible"
    ).filter(
        has_text="Login"
    )

    print(
        "Visible Login buttons:",
        login_button.count()
    )

    if login_button.count() == 0:

        print(
            "Candidate Login button not found"
        )

        return False

    # Click actual Login button
    login_button.last.click()

    print(
        "Candidate Login button clicked"
    )

    # --------------------------------
    # 9. Wait for SSC response
    # --------------------------------

    page.wait_for_timeout(5000)

    # --------------------------------
    # 10. Verify Login
    # --------------------------------

    if is_logged_in(page):

        print("Login successful")

        return True

    else:

        print("Login may have failed")

        return False