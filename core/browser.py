from playwright.async_api import async_playwright
from playwright_stealth import stealth

async def launch_browser(headless=False):
    p = await async_playwright().start()
    
    # 1. HARDENED LAUNCH ARGUMENTS
    # We add arguments that hide the 'headless' nature and disable web-security flags 
    # that Google uses to fingerprint you.
    browser = await p.chromium.launch(
        headless=headless,
        args=[
            "--disable-blink-features=AutomationControlled",
            "--no-sandbox",
            "--disable-infobars",
            "--window-position=0,0",
            "--ignore-certificate-errors",
            "--disable-extensions",
            "--disable-notifications"
        ]
    )

    # 2. ENHANCED CONTEXT (Human Fingerprinting)
    # Websites check if your language matches your IP and if your screen size is realistic.
    context = await browser.new_context(
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
        viewport={'width': 1920, 'height': 1080},
        device_scale_factor=1,
        is_mobile=False,
        has_touch=False,
        locale="en-US",
        timezone_id="America/New_York", # Set this to match your target area
        permissions=["geolocation"]
    )

    # IMPORTANT: stealth_async must be applied to the PAGE, not the context.
    # I will show how to apply this in your main loop as well.
    
    return p, browser, context