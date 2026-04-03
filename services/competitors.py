async def find_competitors(context, business_name, city):
    page = await context.new_page()
    try:
        query = f"{business_name} {city} competitors"
        await page.goto(f"https://www.google.com/search?q={query.replace(' ', '+')}")
        # Look for the 'People also search for' or similar business names
        competitor_elements = page.locator('div[data-attrid="title"]')
        results = []
        count = await competitor_elements.count()
        for i in range(min(count, 3)):
            name = await competitor_elements.nth(i).inner_text()
            if name.lower() not in business_name.lower():
                results.append(name)
        await page.close()
        return ", ".join(results) if results else "Not listed"
    except:
        await page.close()
        return "N/A"