import asyncio
import sys
from config import *
from core.browser import launch_browser
from services.maps import scrape_maps
from services.website import scrape_website
from services.sheets import setup_sheet


async def run():
    sheet = await setup_sheet(SHEET_NAME)

    p, browser, context = await launch_browser(HEADLESS)
    page = await context.new_page()

    print("🚀 Scraping Google Maps...")
    leads = await scrape_maps(page, SEARCH_QUERY, TOTAL_LEADS)

    print(f"📊 Found {len(leads)} leads. Now visiting websites...")

    for i, lead in enumerate(leads):
        try:
            email, f, l = await scrape_website(context, lead["website"])

            sheet.append_row([
                lead["name"],
                f,
                l,
                email,
                lead["website"] or "N/A",
                lead["phone"],
                lead["address"]
            ])

            print(f"✅ {i+1}: {lead['name']}")

            # 🛑 Anti-block delay
            await asyncio.sleep(DELAY_BETWEEN_SITES)

        except Exception as e:
            print("Error:", e)

    await browser.close()
    await p.stop()

    print("🎉 Done!")


if __name__ == "__main__":
    asyncio.run(run())