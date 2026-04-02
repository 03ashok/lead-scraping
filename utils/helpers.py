import re
from bs4 import BeautifulSoup

def clean_google_url(url):
    if not url: return None
    if url.startswith("/url?q="):
        return url.split("/url?q=")[1].split("&")[0]
    return url

def clean_email(email):
    if not email: return None
    # Removes trailing dots or commas often caught by regex
    return email.strip().strip('.,;:!?')

def extract_emails(text):
    # Improved regex to catch more variations
    pattern = r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+"
    found = re.findall(pattern, text)
    # Filter out common image file extensions that look like emails
    return list(set([clean_email(e) for e in found if not e.lower().endswith(('.png', '.jpg', '.jpeg', '.webp', '.gif', '.svg'))]))

def extract_emails_from_soup(soup):
    """Priority: Pulls emails from clickable 'mailto' links."""
    emails = set()
    for a in soup.select('a[href^="mailto:"]'):
        href = a.get('href', '')
        email = href.replace('mailto:', '').split('?')[0].strip()
        if email:
            emails.add(clean_email(email))
    return list(emails)

def extract_name_from_soup(soup):
    """Hunts for the Owner/CEO name by looking for title labels."""
    labels = ["owner", "ceo", "founder", "manager", "president", "principal"]
    
    # Check all common text tags
    for tag in soup.find_all(['p', 'div', 'span', 'h1', 'h2', 'h3', 'li']):
        content = tag.get_text().strip()
        if any(word in content.lower() for word in labels):
            # Clean the string by removing the label word and any colons
            clean_text = content
            for word in labels:
                clean_text = re.sub(f"(?i){word}\\s*:?", "", clean_text).strip()
            
            # If 2-3 words remain, it's very likely a human name (e.g., 'John Smith')
            parts = clean_text.split()
            if 2 <= len(parts) <= 3:
                # Basic check to ensure it's not a sentence
                if all(p[0].isupper() for p in parts if p[0].isalpha()):
                    return parts[0], " ".join(parts[1:])
    
    return "Unknown", "Unknown"

def parse_address(full_address):
    """Splits a single string into Street, City, State, and Zip."""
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

async def safe_text(locator):
    try:
        if await locator.count() > 0:
            return (await locator.first.inner_text()).strip()
    except:
        pass
    return "N/A"