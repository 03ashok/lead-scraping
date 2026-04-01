import re

def clean_google_url(url):
    if not url:
        return None
    if url.startswith("/url?q="):
        return url.split("/url?q=")[1].split("&")[0]
    return url


def extract_emails(text):
    pattern = r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+"
    emails = list(set(re.findall(pattern, text)))
    return [
        e for e in emails
        if not e.lower().endswith((".png", ".jpg", ".jpeg", ".webp"))
    ]


async def safe_text(locator):
    try:
        if await locator.count() > 0:
            return await locator.first.inner_text()
    except:
        pass
    return "N/A"