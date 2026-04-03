import re
import time
import json
from bs4 import BeautifulSoup

# ------------------ CLEANING ------------------

def clean_google_url(url):
    if not url: return None
    if url.startswith("/url?q="):
        return url.split("/url?q=")[1].split("&")[0]
    return url

def clean_email(email):
    if not email: return None
    return email.strip().strip('.,;:!?')

# ------------------ EMAIL EXTRACTION ------------------

def extract_emails(text):
    if not text: return []
    
    pattern = r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+"
    found = re.findall(pattern, text)

    cleaned = []
    for e in found:
        e = clean_email(e)
        # ❌ remove junk emails
        if any(x in e.lower() for x in ["example", "test", "mapbox", "wix", "wordpress"]):
            continue
        if e.lower().endswith(('.png', '.jpg', '.jpeg', '.webp', '.gif', '.svg')):
            continue
        cleaned.append(e)

    return list(set(cleaned))


def extract_emails_from_soup(soup):
    emails = set()

    # 1. mailto links (HIGH VALUE)
    for a in soup.select('a[href^="mailto:"]'):
        href = a.get('href', '')
        email = href.replace('mailto:', '').split('?')[0].strip()
        if email:
            emails.add(clean_email(email))

    # 2. full page text
    emails.update(extract_emails(soup.get_text(" ")))

    # 3. footer emails (VERY IMPORTANT)
    footer = soup.find("footer")
    if footer:
        emails.update(extract_emails(footer.get_text(" ")))

    return list(emails)


def extract_emails_obfuscated(text):
    """Handle emails like: info [at] company [dot] com"""
    if not text: return []
    
    text = text.replace("[at]", "@").replace("(at)", "@")
    text = text.replace("[dot]", ".").replace("(dot)", ".")
    
    return extract_emails(text)

# ------------------ NAME EXTRACTION ------------------

def extract_name_from_soup(soup):
    """
    Improved name detection:
    - prioritizes headings
    - filters garbage words
    """
    candidates = []

    # 1. Check headings first (BEST SOURCE)
    for tag in soup.find_all(['h1', 'h2', 'h3']):
        text = tag.get_text(strip=True)
        if 2 <= len(text.split()) <= 3:
            candidates.append(text)

    # 2. Owner/CEO fallback (your original logic improved)
    labels = ["owner", "ceo", "founder", "president", "principal", "director"]
    for tag in soup.find_all(['p', 'div', 'span', 'li']):
        content = tag.get_text().strip()
        if any(word in content.lower() for word in labels):
            clean_text = content
            for word in labels:
                clean_text = re.sub(f"(?i){word}\\s*:?", "", clean_text).strip()
            candidates.append(clean_text)

    # 3. Filter bad results
    blacklist = [
        "home", "about", "contact", "services", "resources",
        "plumbing", "heating", "cooling", "hvac", "welcome"
    ]

    for name in candidates:
        lower = name.lower()
        if any(b in lower for b in blacklist):
            continue

        parts = name.split()
        if 2 <= len(parts) <= 3 and all(p[0].isupper() for p in parts if p[0].isalpha()):
            return parts[0], " ".join(parts[1:])

    return "Unknown", "Unknown"

# ------------------ TECH AUDIT ------------------

async def audit_technical(page, url):
    audit = {"cms": "Custom", "ssl": "No", "responsive": "No", "speed": "0s"}
    try:
        if url.startswith("https"): audit["ssl"] = "Yes"
        content = await page.content()

        # CMS Detection
        if "wp-content" in content: audit["cms"] = "WordPress"
        elif "shopify" in content.lower(): audit["cms"] = "Shopify"
        elif "wix.com" in content: audit["cms"] = "Wix"

        # Mobile Check
        if await page.locator('meta[name="viewport"]').count() > 0:
            audit["responsive"] = "Yes"

        # Speed Check
        timing = await page.evaluate("() => JSON.stringify(window.performance.timing)")
        t = json.loads(timing)
        load_time = (t['loadEventEnd'] - t['navigationStart']) / 1000
        audit["speed"] = f"{max(0, load_time):.2f}s"

    except:
        pass

    return audit

# ------------------ ADDRESS ------------------

def parse_address(full_address):
    if not full_address or full_address == "N/A":
        return "N/A", "N/A", "N/A", "N/A"

    parts = [p.strip() for p in full_address.split(',')]

    if len(parts) >= 3:
        street = parts[0]
        city = parts[1]
        state_zip = parts[2].split()

        state = state_zip[0] if len(state_zip) > 0 else "N/A"
        zip_code = state_zip[1] if len(state_zip) > 1 else "N/A"

        return street, city, state, zip_code

    return full_address, "N/A", "N/A", "N/A"

# ------------------ SAFE TEXT ------------------

async def safe_text(locator):
    try:
        if await locator.count() > 0:
            return (await locator.first.inner_text()).strip()
    except:
        pass
    return "N/A"