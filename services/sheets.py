import gspread
from google.oauth2.service_account import Credentials

SERVICE_ACCOUNT_FILE = "service_account.json"

async def setup_sheet(sheet_name):
    creds = Credentials.from_service_account_file(
        SERVICE_ACCOUNT_FILE,
        scopes=[
            "https://www.googleapis.com/auth/spreadsheets",
            "https://www.googleapis.com/auth/drive"
        ]
    )

    client = gspread.authorize(creds)

    sheet = client.open(sheet_name).sheet1

    sheet.update(
        values=[["Company", "First Name", "Last Name", "Email", "Website", "Phone", "Address"]],
        range_name="A1"
    )

    return sheet