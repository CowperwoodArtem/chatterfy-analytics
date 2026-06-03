"""Вход в Chatterfy и дамп того, что за логином."""
import asyncio
import sys
from playwright.async_api import async_playwright

CDP = "http://127.0.0.1:18800"
EMAIL = sys.argv[1]
PASSWORD = sys.argv[2]
OUT_DIR = "/tmp"

async def main():
    async with async_playwright() as p:
        b = await p.chromium.connect_over_cdp(CDP)
        page = None
        for ctx in b.contexts:
            for pg in ctx.pages:
                if "chatterfy" in pg.url:
                    page = pg; break
            if page: break
        if not page:
            print("no chatterfy page"); return

        # 1. Email
        email_input = page.get_by_label("Email")
        await email_input.fill(EMAIL)
        print(f"email filled")

        # 2. Password
        pw_input = page.get_by_label("Enter at least 8+ characters")
        await pw_input.fill(PASSWORD)
        print(f"password filled")

        await page.screenshot(path=f"{OUT_DIR}/chatterfy_filled.png")
        print(f"shot: filled form")

        # 3. Submit
        await page.get_by_role("button", name="Sign In").click()
        print("clicked Sign In")

        # 4. Wait for navigation OR error
        try:
            await page.wait_for_load_state("networkidle", timeout=15000)
        except Exception as e:
            print(f"wait timeout: {e}")

        await asyncio.sleep(3)  # extra for SPA hydration
        await page.screenshot(path=f"{OUT_DIR}/chatterfy_after_login.png", full_page=True)
        print(f"url after login: {page.url}")
        print(f"title after login: {await page.title()}")

        # 5. Dump visible text + any error
        body = await page.evaluate("() => document.body.innerText")
        print(f"\n--- BODY (first 2000) ---\n{body[:2000]}")

        # 6. URL fingerprint
        cookies = await page.context.cookies()
        for c in cookies:
            if "chatterfy" in c.get("domain",""):
                print(f"cookie: {c['name']}={c['value'][:20]}... domain={c['domain']}")

asyncio.run(main())
