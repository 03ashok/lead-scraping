import gspread
import csv
import os
from google.oauth2.service_account import Credentials
from config import SERVICE_ACCOUNT_FILE, CSV_BACKUP_FILE

class SheetManager:
    def __init__(self, sheet_name, city_name):
        self.sheet_name = sheet_name
        self.city_name = city_name.capitalize() # e.g., "Dallas"
        self.sheet = None
        self.headers = [
            "Company", "First Name", "Last Name", "Email", "Website", 
            "Phone", "Street", "City", "State", "Zip", "Rating"
        ]
        
        if not os.path.exists(CSV_BACKUP_FILE):
            with open(CSV_BACKUP_FILE, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(self.headers)

    def connect(self):
        creds = Credentials.from_service_account_file(
            SERVICE_ACCOUNT_FILE,
            scopes=[
                "https://www.googleapis.com/auth/spreadsheets",
                "https://www.googleapis.com/auth/drive"
            ]
        )
        client = gspread.authorize(creds)
        try:
            spreadsheet = client.open(self.sheet_name)
            
            # --- MULTI-TAB LOGIC ---
            try:
                # Try to open existing city tab
                self.sheet = spreadsheet.worksheet(self.city_name)
            except gspread.exceptions.WorksheetNotFound:
                # Create it if it doesn't exist
                self.sheet = spreadsheet.add_worksheet(title=self.city_name, rows="1000", cols="20")
                self.sheet.update(values=[self.headers], range_name="A1")
                print(f"🆕 Created new tab for: {self.city_name}")

        except Exception as e:
            print(f"⚠️ Sheets Error: {e}. (Will still save to CSV)")

    def get_existing_domains(self):
        existing_domains = set()
        if os.path.exists(CSV_BACKUP_FILE):
            with open(CSV_BACKUP_FILE, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    domain = row.get("Website")
                    if domain and domain != "N/A":
                        clean_domain = domain.replace("https://", "").replace("http://", "").replace("www.", "").strip("/")
                        existing_domains.add(clean_domain)
        return existing_domains

    def save_lead(self, row_data):
        if self.sheet:
            try:
                self.sheet.append_row(row_data)
            except Exception as e:
                print(f"⚠️ Failed to upload to Google: {e}")

        with open(CSV_BACKUP_FILE, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(row_data)

async def setup_sheet(name, city):
    manager = SheetManager(name, city)
    manager.connect()
    return manager