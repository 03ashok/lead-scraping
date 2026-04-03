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
        
        # --- UPDATED HEADERS TO MATCH AUDIT DATA ---
        self.headers = [
            "Company", "First Name", "Last Name", "Email", "Website", 
            "Phone", "Street", "City", "State", "Zip", "Rating",
            "CMS Used", "SSL Secure", "Mobile Ready", "Load Speed", 
            "Broken Links", "Top Competitors"
        ]
        
        # Create CSV backup if it doesn't exist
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
                # Create it if it doesn't exist (Increased columns for the new data)
                self.sheet = spreadsheet.add_worksheet(title=self.city_name, rows="1000", cols="25")
                self.sheet.update(values=[self.headers], range_name="A1")
                print(f"🆕 Created new tab for: {self.city_name}")

        except Exception as e:
            print(f"⚠️ Sheets Error: {e}. (Will still save to CSV)")

    def get_existing_domains(self):
        """Used for Deduplication: Loads domains from CSV to avoid re-scraping."""
        existing_domains = set()
        if os.path.exists(CSV_BACKUP_FILE):
            try:
                with open(CSV_BACKUP_FILE, 'r', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        domain = row.get("Website")
                        if domain and domain != "N/A":
                            # Clean domain for matching
                            clean_domain = domain.replace("https://", "").replace("http://", "").replace("www.", "").strip("/")
                            existing_domains.add(clean_domain)
            except Exception as e:
                print(f"⚠️ Error reading backup: {e}")
        return existing_domains

    def save_lead(self, row_data):
        """Saves a lead to both Google Sheets and local CSV."""
        # 1. Save to Google Sheets
        if self.sheet:
            try:
                self.sheet.append_row(row_data)
            except Exception as e:
                print(f"⚠️ Failed to upload to Google: {e}")

        # 2. Save to Local CSV (Always happens as a safety net)
        with open(CSV_BACKUP_FILE, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(row_data)

async def setup_sheet(name, city):
    manager = SheetManager(name, city)
    manager.connect()
    return manager 