# --- GOOGLE SHEETS CONFIG ---
SHEET_NAME = "lead-scraping"
SERVICE_ACCOUNT_FILE = "service_account.json"
CSV_BACKUP_FILE = "leads_backup.csv"  # 🆕 Local backup file

# --- SEARCH CONFIG ---
# This is now a "Base" query; the city from the command line will be added to it.
BASE_QUERY = "Plumbing and HVAC companies in"
TOTAL_LEADS = 20 

# --- BROWSER CONFIG ---
HEADLESS = False  

# --- ANTI-BLOCKING DELAYS ---
MAPS_WAIT_MIN = 3
MAPS_WAIT_MAX = 6
SITE_WAIT_MIN = 5
SITE_WAIT_MAX = 12