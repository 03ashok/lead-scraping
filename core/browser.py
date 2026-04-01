from playwright.async_api import async_playwright

async def launch_browser(headless=False):
    p = await async_playwright().start()
    browser = await p.chromium.launch(headless=headless)

    context = await browser.new_context(
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
    )

    return p, browser, context