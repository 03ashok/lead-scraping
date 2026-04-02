import asyncio
import random  # 🚨 FIXED: This was the missing piece!
from bs4 import BeautifulSoup
from utils.helpers import extract_emails, extract_emails_from_soup, extract_name_from_soup

async def scrape_website(context, url):
    if not url or "google.com" in url:
        return "N/A", "N/A", "N/A"

    page = await context.new_page()
    # Setting a realistic User-Agent makes the bot look like a real Chrome browser
    await page.set_extra_http_headers({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    })

    found_emails = set()
    first, last = "Unknown", "Unknown"

    try:
        # 1. Visit the Homepage first
        await page.goto(url, timeout=20000, wait_until="domcontentloaded")
        content = await page.content()
        soup = BeautifulSoup(content, "html.parser")
        
        # Collect any emails found on the homepage
        found_emails.update(extract_emails_from_soup(soup))
        found_emails.update(extract_emails(content))
        
        # Try to find the name on the homepage
        first, last = extract_name_from_soup(soup)

        # 2. Identify "High Value" pages (About, Team, Contact)
        # TEACHER TIP: I added 'bio' and 'management' to your list!
        target_keywords = ["about", "team", "staff", "owner", "leadership", "contact", "meet", "bio", "management"]
        links = await page.locator('a').all()
        sub_page_urls = []

        for link in links:
            try:
                link_text = (await link.inner_text()).lower()
                href = await link.get_attribute("href")
                
                if href and any(k in link_text for k in target_keywords):
                    # Clean the URL (handle relative links like '/about')
                    if not href.startswith("http"):
                        href = url.rstrip('/') + '/' + href.lstrip('/')
                    if href not in sub_page_urls:
                        sub_page_urls.append(href)
            except:
                continue
            
            if len(sub_page_urls) >= 3: # Check up to 3 sub-pages to keep it fast
                break

        # 3. Visit those sub-pages to find the "Head Person" and company emails
        for sub_url in sub_page_urls:
            # Optimization: If we already found a name and an email, we can stop
            if first != "Unknown" and len(found_emails) >= 2:
                break

            try:
                await page.goto(sub_url, timeout=12000, wait_until="domcontentloaded")
                sub_content = await page.content()
                sub_soup = BeautifulSoup(sub_content, "html.parser")
                
                # Hunt for emails and names on the sub-page
                found_emails.update(extract_emails_from_soup(sub_soup))
                found_emails.update(extract_emails(sub_content))
                
                if first == "Unknown":
                    first, last = extract_name_from_soup(sub_soup)
                
                # Using random here now works because of the import at the top!
                await asyncio.sleep(random.uniform(1.5, 3.0)) 
            except:
                continue

        await page.close()
        
        # Format the emails as a single string for the spreadsheet
        email_str = ", ".join(list(found_emails)) if found_emails else "None Found"
        return email_str, first, last

    except Exception:
        await page.close()
        return "Unreachable", "N/A", "N/A"