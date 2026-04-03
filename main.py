import asyncio
import random
import sys
from config import *
from core.browser import launch_browser
from services.maps import scrape_maps
from services.website import scrape_website
from services.sheets import setup_sheet

async def run():
    # 1. Handle Command Line City Input
    if len(sys.argv) < 2:
        print("❌ Error: Please provide a city name (e.g., python main.py dallas)")
        return
    
    city_input = sys.argv[1]
    full_query = f"{BASE_QUERY} {city_input}"
    
    # 2. Setup (Now passing city_input for the Google Sheet Tab)
    manager = await setup_sheet(SHEET_NAME, city_input)
    
    # 3. Load Master History from CSV
    history = manager.get_existing_domains()
    print(f"📚 Loaded {len(history)} previous leads. I will skip these to save time.")

    p, browser, context = await launch_browser(HEADLESS)
    page = await context.new_page()

    print(f"🚀 Starting search for: {full_query}")
    leads = await scrape_maps(page, full_query, TOTAL_LEADS)
    
    # 4. Processing Loop
    for i, lead in enumerate(leads):
        raw_url = lead.get("website", "") or ""
        clean_url = raw_url.replace("https://", "").replace("http://", "").replace("www.", "").strip("/")

        # 🛑 MASTER DEDUPLICATION CHECK
        if clean_url in history and clean_url != "":
            print(f"⏭️ Skipping {lead['name']} (Already in your database)")
            continue
            
        print(f"🔍 New Lead Found! Scraping: {lead['name']}")
        
        # 5. Deep Scraping
        try:
            # FIX: unpack all 4 values
            email, f_name, l_name, tech_data = await scrape_website(context, lead.get("website", ""))
        except Exception as e:
            print(f"❌ Failed scraping {lead['name']}: {e}")
            email, f_name, l_name, tech_data = "N/A", "N/A", "N/A", {}

        if clean_url:
            history.add(clean_url)

        # 6. Data Row Preparation
        row = [
            lead.get("name", "N/A"),
            f_name,
            l_name,
            email,
            lead.get("website", "N/A"),
            lead.get("phone", "N/A"),
            lead.get("street", "N/A"),
            lead.get("city", "N/A"),
            lead.get("state", "N/A"),
            lead.get("zip", "N/A"),
            lead.get("rating", "N/A"),
            tech_data.get("cms", ""),
            tech_data.get("ssl", ""),
            tech_data.get("mobile_responsive", ""),
            tech_data.get("load_speed", ""),
            tech_data.get("broken_links", 0)
        ]

        # 7. Saving
        manager.save_lead(row)
        print(f"✅ {i+1}/{len(leads)} Saved: {lead['name']}")

        # 8. Human-like Delay
        wait = random.uniform(SITE_WAIT_MIN, SITE_WAIT_MAX)
        print(f"💤 Sleeping {wait:.1f}s...")
        await asyncio.sleep(wait)

    await browser.close()
    await p.stop()
    print(f"🎉 Task Finished! Data saved to Google Sheets and {CSV_BACKUP_FILE}")

if __name__ == "__main__":
    asyncio.run(run())