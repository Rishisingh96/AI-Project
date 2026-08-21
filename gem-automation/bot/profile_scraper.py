from playwright.sync_api import Page


DASHBOARD_URL = "https://ssc.gov.in/candidate-portal/dashboard"


def extract_profile(page: Page):

    # --------------------------------
    # Dashboard check
    # --------------------------------

    if "/candidate-portal/dashboard" not in page.url:

        print("Not on dashboard. Opening dashboard...")

        page.goto(
            DASHBOARD_URL,
            wait_until="domcontentloaded"
        )

        page.wait_for_timeout(3000)

    else:

        print("Already on dashboard. Skipping navigation.")

    # --------------------------------
    # Wait for profile content
    # --------------------------------

    page.wait_for_timeout(2000)

    page_text = page.locator("body").inner_text()

    print("\nDashboard loaded.")

    # --------------------------------
    # Profile extraction
    # --------------------------------

    profile = parse_profile(page_text)

    print("\n========== PROFILE ==========\n")

    for key, value in profile.items():
        print(f"{key}: {value}")

    print("\n=============================\n")

    return profile


def parse_profile(text: str):

    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    profile = {
        "name": "",
        "registration_number": "",
        "father_name": "",
        "mother_name": "",
        "mobile_number": "",
        "email": "",
        "address": ""
    }

    # --------------------------------
    # Name
    # --------------------------------

    if "RISHI SINGH" in lines:
        profile["name"] = "RISHI SINGH"

    # --------------------------------
    # Registration Number
    # --------------------------------

    for line in lines:

        if line.startswith("Reg. No"):

            profile["registration_number"] = (
                line.replace("Reg. No :", "")
                .strip()
            )

    # --------------------------------
    # Father Name
    # --------------------------------

    if "Father’s Name" in lines:

        index = lines.index("Father’s Name")

        if index > 0:
            profile["father_name"] = lines[index - 1]

    # --------------------------------
    # Mother Name
    # --------------------------------

    if "Mother’s Name" in lines:

        index = lines.index("Mother’s Name")

        if index > 0:
            profile["mother_name"] = lines[index - 1]

    # --------------------------------
    # Mobile
    # --------------------------------

    for line in lines:

        if line.isdigit() and len(line) == 10:

            profile["mobile_number"] = line

            break

    # --------------------------------
    # Email
    # --------------------------------

    for line in lines:

        if "@" in line:

            profile["email"] = line

            break

    # --------------------------------
    # Address
    # --------------------------------

    if "Address" in lines:

        index = lines.index("Address")

        if index > 0:

            profile["address"] = lines[index - 1]

    return profile