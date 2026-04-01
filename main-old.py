import asyncio
import re
import gspread
from google.oauth2.service_account import Credentials
from playwright.async_api import async_playwright
from bs4 import BeautifulSoup

# --- CONFIGURATION ---
SHEET_NAME = "lead-scraping"
SEARCH_QUERY = "Plumbing companies in Miami FL"
TOTAL_LEADS = 50
SERVICE_ACCOUNT_FILE = "service_account.json"

# --- GOOGLE SHEETS SETUP ---
async def setup_sheets():
    scope = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive"
    ]
    creds = Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=scope)
    client = gspread.authorize(creds)

    try:
        return client.open(SHEET_NAME).sheet1
    except Exception:
        print(f"⚠️ Share your sheet with this email: {creds.service_account_email}")
        raise

# --- WEBSITE SCRAPER ---
async def deep_scrape_website(context, url):
    if not url or "google.com" in url:
        return "N/A", "N/A", "N/A"

    page = await context.new_page()

    try:
        await page.goto(url, timeout=15000, wait_until="domcontentloaded")
        html = await page.content()
        soup = BeautifulSoup(html, "html.parser")

        # Emails
        email_pattern = r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+"
        emails = list(set(re.findall(email_pattern, html)))
        emails = [e for e in emails if not e.lower().endswith((".png", ".jpg", ".jpeg", ".webp"))]

        # Owner
        owner_search = soup.find(string=re.compile(r"Owner|CEO|Founder|President", re.I))
        first, last = "Unknown", "Unknown"

        if owner_search:
            text = owner_search.find_parent().get_text().split()
            if len(text) >= 2:
                first, last = text[0], text[1]

        await page.close()
        return ", ".join(emails) or "None Found", first, last

    except:
        await page.close()
        return "Unreachable", "N/A", "N/A"

# --- SAFE TEXT HELPER ---
async def safe_text(locator):
    try:
        if await locator.count() > 0:
            return await locator.first.inner_text()
    except:
        pass
    return "N/A"

# --- MAIN SCRAPER ---
async def run_scraper():
    sheet = await setup_sheets()

    sheet.update(
        values=[["Company", "First Name", "Last Name", "Email", "Website", "Phone", "Address"]],
        range_name="A1"
    )

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
        )
        page = await context.new_page()

        print(f"🚀 Searching: {SEARCH_QUERY}")
        await page.goto(f"https://www.google.com/maps/search/{SEARCH_QUERY.replace(' ', '+')}")

        # Scroll results
        for _ in range(6):
            await page.mouse.wheel(0, 6000)
            await asyncio.sleep(2)

        listings = await page.locator("a.hfpxzc").all()
        print(f"📊 Found {len(listings)} listings")

        for i, listing in enumerate(listings[:TOTAL_LEADS]):
            try:
                await listing.click()
                await asyncio.sleep(3)

                name = await safe_text(page.locator("h1.DUwDvf"))

                addr = await safe_text(page.locator('button[data-item-id="address"]'))

                site = None
                if await page.locator('a[data-item-id="authority"]').count() > 0:
                    site = await page.locator('a[data-item-id="authority"]').first.get_attribute("href")

                # ✅ FIXED PHONE (robust)
                phone = "N/A"
                phone_locator = page.locator('button[data-item-id^="phone:tel:"]')

                if await phone_locator.count() > 0:
                    label = await phone_locator.first.get_attribute("aria-label")
                    if label:
                        phone = label.replace("Phone: ", "").strip()

                email, f_name, l_name = await deep_scrape_website(context, site)

                sheet.append_row([
                    name, f_name, l_name,
                    email, site or "N/A",
                    phone, addr
                ])

                print(f"✅ {i+1}: {name}")

            except Exception as e:
                print(f"⚠️ Error at {i}: {e}")

        await browser.close()
        print("🎉 Done!")

if __name__ == "__main__":
    asyncio.run(run_scraper())