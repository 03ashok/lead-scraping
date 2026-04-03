# --- GOOGLE SHEETS CONFIG ---
SHEET_NAME = "lead-scraping"
SERVICE_ACCOUNT_FILE = "service_account.json"
CSV_BACKUP_FILE = "leads_backup.csv"

# --- SEARCH CONFIG ---
BASE_QUERY = "Plumbing and HVAC companies in"
TOTAL_LEADS = 20

# --- BROWSER CONFIG ---
HEADLESS = False  # Set to True once you confirm it works

# --- ANTI-BLOCKING DELAYS ---
MAPS_WAIT_MIN = 4
MAPS_WAIT_MAX = 8
SITE_WAIT_MIN = 8
SITE_WAIT_MAX = 15 # Increased for technical audits