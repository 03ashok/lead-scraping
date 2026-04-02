import asyncio
import random
from utils.helpers import clean_google_url, safe_text, parse_address

async def scrape_maps(page, query, total):
    results = []
    # Search URL for Google Maps
    search_url = f"https://www.google.com/maps/search/{query.replace(' ', '+')}"
    
    print(f"🌐 Navigating to: {search_url}")
    await page.goto(search_url)
    
    # 1. Wait for the results feed to appear
    try:
        await page.wait_for_selector('div[role="feed"]', timeout=15000)
    except:
        print("⚠️ Could not find the results feed. Google might be showing a single result or a different layout.")
        return []

    # 2. --- DYNAMIC SCROLLING ---
    print(f"Scrolling to find {total} local businesses...")
    
    feed_selector = 'div[role="feed"]'
    
    while len(await page.locator("a.hfpxzc").all()) < total:
        # TEACHER'S FIX: Hover over the feed first, then scroll the PAGE mouse
        await page.locator(feed_selector).hover()
        await page.mouse.wheel(0, 5000) 
        
        await asyncio.sleep(random.uniform(2, 4))
        
        # Check if we hit the end of the results
        if await page.get_by_text("You've reached the end of the list").is_visible():
            print("🏁 Reached the end of Google Maps results.")
            break

    listings = await page.locator("a.hfpxzc").all()
    print(f"✅ Found {len(listings)} potential leads. Starting deep extraction...")
    
    # 3. --- DATA COLLECTION ---
    for listing in listings[:total]:
        try:
            # Human-like click to open the details pane
            await listing.click()
            # Wait for the details pane to load data
            await asyncio.sleep(random.uniform(3.0, 5.0)) 

            # Extract business details using the robust selectors
            name = await safe_text(page.locator("h1.DUwDvf"))
            raw_addr = await safe_text(page.locator('button[data-item-id="address"]'))
            
            # Use our helper to split the messy address string into columns
            street, city, state, zip_code = parse_address(raw_addr)

            # Rating Extraction
            rating = "N/A"
            rating_loc = page.locator('span.ceNzR').first
            if await rating_loc.count() > 0:
                label = await rating_loc.get_attribute("aria-label")
                if label:
                    # Extracts "4.5" from "4.5 stars"
                    rating = label.split()[0]

            # Website Extraction
            site = None
            site_btn = page.locator('a[data-item-id="authority"]')
            if await site_btn.count() > 0:
                raw_url = await site_btn.first.get_attribute("href")
                site = clean_google_url(raw_url)

            # Phone Extraction
            phone = "N/A"
            phone_btn = page.locator('button[data-item-id^="phone:tel:"]')
            if await phone_btn.count() > 0:
                phone_label = await phone_btn.first.get_attribute("aria-label")
                # Removes the "Phone: " prefix from the aria-label
                phone = phone_label.replace("Phone: ", "").strip()

            results.append({
                "name": name, 
                "website": site, 
                "phone": phone,
                "street": street, 
                "city": city, 
                "state": state, 
                "zip": zip_code,
                "rating": rating
            })
            
            print(f"📍 Scraped: {name} | {city}")

        except Exception as e:
            # If one listing fails, don't stop the whole script—just move to the next
            continue

    return results