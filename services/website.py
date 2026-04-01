import asyncio
from bs4 import BeautifulSoup
from utils.helpers import extract_emails

async def scrape_website(context, url):
    if not url or "google.com" in url:
        return "N/A", "N/A", "N/A"

    page = await context.new_page()

    try:
        await page.goto(url, timeout=15000)
        html = await page.content()

        soup = BeautifulSoup(html, "html.parser")

        emails = extract_emails(html)

        # owner name
        owner = soup.find(string=lambda t: t and any(x in t.lower() for x in ["owner", "ceo", "founder"]))
        first, last = "Unknown", "Unknown"

        if owner:
            words = owner.split()
            if len(words) >= 2:
                first, last = words[0], words[1]

        await page.close()

        return ", ".join(emails) or "None Found", first, last

    except:
        await page.close()
        return "Unreachable", "N/A", "N/A"