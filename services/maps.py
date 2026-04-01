import asyncio
from utils.helpers import clean_google_url, safe_text

async def scrape_maps(page, query, total):
    results = []

    await page.goto(f"https://www.google.com/maps/search/{query.replace(' ', '+')}")

    for _ in range(5):
        await page.mouse.wheel(0, 6000)
        await asyncio.sleep(2)

    listings = await page.locator("a.hfpxzc").all()

    for listing in listings[:total]:
        try:
            await listing.click()
            await asyncio.sleep(3)

            name = await safe_text(page.locator("h1.DUwDvf"))
            addr = await safe_text(page.locator('button[data-item-id="address"]'))

            # website
            site = None
            if await page.locator('a[data-item-id="authority"]').count() > 0:
                raw = await page.locator('a[data-item-id="authority"]').first.get_attribute("href")
                site = clean_google_url(raw)

            # phone
            phone = "N/A"
            phone_locator = page.locator('button[data-item-id^="phone:tel:"]')
            if await phone_locator.count() > 0:
                label = await phone_locator.first.get_attribute("aria-label")
                if label:
                    phone = label.replace("Phone: ", "").strip()

            results.append({
                "name": name,
                "address": addr,
                "website": site,
                "phone": phone
            })

        except Exception as e:
            print("Maps error:", e)

    return results