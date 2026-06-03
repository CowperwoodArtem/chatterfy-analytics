"""Собрать ВСЕ чаты (без дедупа) — пройтись по всем видимым строкам на каждом шаге скролла."""
import asyncio
import json
import sys
from playwright.async_api import async_playwright

CDP = "http://127.0.0.1:18800"
BOT_ID = sys.argv[1] if len(sys.argv) > 1 else "fe6722a4-e2c6-45b7-9e43-e89a1879e88d"
OUT = f"/tmp/chatterfy_chats_v3_{BOT_ID[:8]}.json"

async def main():
    async with async_playwright() as p:
        b = await p.chromium.connect_over_cdp(CDP)
        for ctx in b.contexts:
            for pg in ctx.pages:
                if "chatterfy" in pg.url:
                    page = pg; break
        await page.goto(f"https://app.chatterfy.ai/bots/{BOT_ID}/chats",
                        wait_until="networkidle", timeout=30000)
        await asyncio.sleep(8)
        try:
            await page.get_by_role("button", name="All", exact=False).first.click()
            await asyncio.sleep(2)
        except: pass

        all_rows = []
        last_count = 0
        no_progress = 0
        for i in range(50):
            # Берём текущие видимые строки
            rows = await page.evaluate("""
                () => {
                    const rows = document.querySelectorAll('.cursor-pointer');
                    const items = [];
                    for (const r of rows) {
                        const t = (r.textContent||'').trim().replace(/\\s+/g, ' ');
                        if (t.length > 5 && t.length < 500 && !t.startsWith('Dashi Eshiev')) {
                            items.push(t);
                        }
                    }
                    return items;
                }
            """)
            for r in rows:
                all_rows.append(r)
            uniq = len(set(all_rows))
            print(f"  iter {i}: collected={len(all_rows)}, unique={uniq}, last_new={len(rows)}")
            # Скроллим
            await page.evaluate("""
                () => {
                    const all = document.querySelectorAll('div, ul, ol');
                    let best = null, bestH = 0;
                    for (const el of all) {
                        const cs = window.getComputedStyle(el);
                        if ((cs.overflowY === 'auto' || cs.overflowY === 'scroll') &&
                            el.scrollHeight > el.clientHeight + 50 &&
                            el.clientHeight > 200) {
                            if (el.scrollHeight > bestH) { bestH = el.scrollHeight; best = el; }
                        }
                    }
                    if (best) best.scrollTop += 600;
                }
            """)
            await asyncio.sleep(1.0)
            if len(rows) == 0:
                no_progress += 1
                if no_progress > 3: break
            else:
                no_progress = 0

        # Дедуп по уникальному тексту
        uniq_rows = list(dict.fromkeys(all_rows))  # preserves order
        print(f"\n--- {len(uniq_rows)} UNIQUE chats ---")
        for c in uniq_rows[:30]:
            print(f"  {c[:200]}")
        with open(OUT, "w", encoding="utf-8") as f:
            json.dump(uniq_rows, f, ensure_ascii=False, indent=2)
        print(f"\nsaved: {OUT} (total: {len(uniq_rows)})")

asyncio.run(main())
