from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, Alignment


OUTPUT_FILE = Path(
    "data/output.xlsx"
)


def save_profile_to_excel(
    profile: dict
):

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    workbook = Workbook()

    sheet = workbook.active

    sheet.title = "SSC Profile"

    # Header
    headers = [
        "Name",
        "Registration Number",
        "Father Name",
        "Mother Name",
        "Mobile Number",
        "Email",
        "Address"
    ]

    for column, header in enumerate(
        headers,
        start=1
    ):

        cell = sheet.cell(
            row=1,
            column=column,
            value=header
        )

        cell.font = Font(
            bold=True
        )

        cell.alignment = Alignment(
            horizontal="center"
        )

    # Data
    values = [
        profile["name"],
        profile["registration_number"],
        profile["father_name"],
        profile["mother_name"],
        profile["mobile_number"],
        profile["email"],
        profile["address"]
    ]

    for column, value in enumerate(
        values,
        start=1
    ):

        cell = sheet.cell(
            row=2,
            column=column,
            value=value
        )

        cell.alignment = Alignment(
            wrap_text=True,
            vertical="top"
        )

    # Column widths
    widths = {
        "A": 25,
        "B": 25,
        "C": 25,
        "D": 25,
        "E": 20,
        "F": 35,
        "G": 70
    }

    for column, width in widths.items():

        sheet.column_dimensions[
            column
        ].width = width

    workbook.save(
        OUTPUT_FILE
    )

    return str(
        OUTPUT_FILE
    )