import asyncio
import random
import time
import re
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from utils.helpers import extract_emails, extract_emails_from_soup, extract_name_from_soup

async def scrape_website(context, url):
    if not url or "google.com" in url or "N/A" in url:
        return "N/A", "N/A", "N/A", {}

    page = await context.new_page()
    
    # 1. TECHNICAL AUDIT INITIALIZATION
    tech_data = {
        "cms": "Custom/Other",
        "ssl": "Yes" if url.startswith("https") else "No",
        "mobile_responsive": "No",
        "load_speed": "0s",
        "broken_links": 0
    }

    found_emails = set()
    first, last = "Unknown", "Unknown"

    try:
        # 2. MEASURE LOAD SPEED & VISIT HOMEPAGE
        start_time = time.perf_counter()
        response = await page.goto(url, timeout=30000, wait_until="domcontentloaded")
        end_time = time.perf_counter()
        
        tech_data["load_speed"] = f"{end_time - start_time:.2f}s"
        
        # Check for Broken Link (Homepage itself)
        if response and response.status >= 400:
            tech_data["broken_links"] += 1

        content = await page.content()
        soup = BeautifulSoup(content, "html.parser")
        
        # 3. CMS DETECTION
        html_low = content.lower()
        if "wp-content" in html_low or "wp-includes" in html_low:
            tech_data["cms"] = "WordPress"
        elif "shopify" in html_low:
            tech_data["cms"] = "Shopify"
        elif "wix.com" in html_low:
            tech_data["cms"] = "Wix"
        elif "squarespace" in html_low:
            tech_data["cms"] = "Squarespace"

        # 4. MOBILE RESPONSIVENESS CHECK
        if soup.find("meta", attrs={"name": "viewport"}):
            tech_data["mobile_responsive"] = "Yes"

        # Homepage Data Extraction
        found_emails.update(extract_emails_from_soup(soup))
        found_emails.update(extract_emails(content))
        first, last = extract_name_from_soup(soup)

        # 5. DEEP LINK DISCOVERY (Find About/Team/Contact)
        target_keywords = ["about", "team", "staff", "owner", "leadership", "contact", "meet", "bio", "management"]
        links = await page.locator('a').all()
        sub_page_urls = []

        for link in links:
            try:
                href = await link.get_attribute("href")
                if not href: continue
                
                # Standardize URL
                full_url = urljoin(url, href)
                
                # Only stay on the same domain
                if urlparse(url).netloc == urlparse(full_url).netloc:
                    link_text = (await link.inner_text()).lower()
                    if any(k in link_text or k in full_url.lower() for k in target_keywords):
                        if full_url not in sub_page_urls and full_url != url:
                            sub_page_urls.append(full_url)
            except:
                continue
            if len(sub_page_urls) >= 4: break # Limit to 4 sub-pages for speed

        # 6. VISIT SUB-PAGES & CHECK FOR BROKEN LINKS
        for sub_url in sub_page_urls:
            try:
                sub_res = await page.goto(sub_url, timeout=15000, wait_until="domcontentloaded")
                
                # Track broken links
                if sub_res and sub_res.status >= 400:
                    tech_data["broken_links"] += 1
                    continue

                sub_content = await page.content()
                sub_soup = BeautifulSoup(sub_content, "html.parser")
                
                found_emails.update(extract_emails_from_soup(sub_soup))
                found_emails.update(extract_emails(sub_content))
                
                if first == "Unknown":
                    first, last = extract_name_from_soup(sub_soup)
                
                await asyncio.sleep(random.uniform(1.0, 2.0)) 
            except:
                tech_data["broken_links"] += 1 # Count timeout/crashes as broken links

        await page.close()
        email_str = ", ".join(list(found_emails)) if found_emails else "None Found"
        
        # Return email, first name, last name, AND the tech audit dictionary
        return email_str, first, last, tech_data

    except Exception:
        await page.close()
        return "Unreachable", "N/A", "N/A", tech_data