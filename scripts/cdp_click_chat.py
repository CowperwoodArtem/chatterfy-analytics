"""Кликнуть через JS-dispatchEvent — обход Playwright click() который не сработал."""
import asyncio
from playwright.async_api import async_playwright

CDP = "http://127.0.0.1:18800"

async def main():
    async with async_playwright() as p:
        b = await p.chromium.connect_over_cdp(CDP)
        for ctx in b.contexts:
            for pg in ctx.pages:
                if "chatterfy" in pg.url:
                    page = pg; break

        # Найдём все строки с cursor-pointer
        result = await page.evaluate("""
            () => {
                const rows = Array.from(document.querySelectorAll('.cursor-pointer'));
                let target = null;
                for (const r of rows) {
                    const t = (r.textContent||'').trim();
                    if (t.includes('Юра') && t.includes('FTD')) {
                        target = r;
                        break;
                    }
                }
                if (!target) return {err: 'not found'};
                const r = target.getBoundingClientRect();
                // Имитируем клик через MouseEvent (что React слушает)
                const events = ['mousedown', 'mouseup', 'click'];
                for (const ev of events) {
                    const e = new MouseEvent(ev, {
                        bubbles: true, cancelable: true, view: window,
                        clientX: r.left + r.width/2, clientY: r.top + r.height/2
                    });
                    target.dispatchEvent(e);
                }
                return {ok: true, text: target.textContent.trim().slice(0,100), x: r.left, y: r.top};
            }
        """)
        print(f"click result: {result}")
        await asyncio.sleep(8)
        await page.screenshot(path="/tmp/chatterfy_yura_v2.png", full_page=True)
        txt = await page.evaluate("() => document.body.innerText")
        print(f"url: {page.url}")
        print(f"len: {len(txt)}")
        print(txt[:2500])

asyncio.run(main())
