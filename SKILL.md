---
name: chatterfy-analytics
description: When the user asks to pull data from Chatterfy (chatterfy.ai) — chats, leads, funnel, manager stats, visualizations — drive the admin UI through CloakBrowser (chip-relay) + Playwright, parse the React-SPA DOM, and produce stats. Use for: "scrape Chatterfy", "show our chats", "funnel stats", "manager analysis", "RD/FTD breakdown", "reactivate NO_ANSWER leads", "open chat in Chatterfy". Do NOT use for: posting messages to clients (out-of-scope), or any non-chatterfy.ai site.
---

# Chatterfy analytics via chip-relay + Playwright

Chatterfy is a Telegram-bot-management SaaS (app.chatterfy.ai). It has no public API for reading chat history or lead status. The only reliable way to extract data is to drive the admin UI inside a stealth browser.

## Stack

- **chip-relay** (CloakBrowser + Playwright, anti-detect profile at `~/.hermes/cache/chip-relay/chrome-profile/`)
- CDP endpoint: `http://127.0.0.1:18800`
- macOS, headless browser (CloakBrowser runs as a headed-but-minimized Chrome, not headless Chromium)

## What you can extract from the DOM

For every chat row, the DOM contains (concatenated into one text blob per row, no separators):
- Client display name (1+ words, often preceded by a 1-letter avatar token like "Ю" before "Юра")
- One or more stage tags: `FTD`, `FTM`, `REG`, `RD`, `QUAL`, `NO_ANSWER`, `SPAM`
- Extra tags: `SET RD`, `Открутить объем`, `Зарегистрированный`, `Бот подключен`, `Ждем перерегу`, `RD_Есть депозит на втором брокере`, `RD_Определение потребностей`, `Viskas Premium [CRYPTO]`
- Age: `a month` / `2 months` / `3 months` / `weeks` / `days` / `hours`
- Last-message preview (free text, may be long)
- Tags and time are **concatenated** to the name without spaces — e.g. `"ЮЮраFTD2 monthsБез проблем. На связи🤝Зарегистрированный"`

What the DOM does **not** contain (verified June 2026):
- Numeric Telegram user IDs (only `@username` is exposed on the chat row, the numeric ID is hidden in the right-side panel after clicking the chat)
- Manager name on the chat row (the manager is shown in the chat-open panel, not in the list)
- Message history (only the latest preview is in the list — full history requires opening each chat)

## Bot IDs (verified, in account `ego_imperium@mail.ru`)

The account is on the **Artur FX** company. Two bots:

| Bot | Telegram | bot_id |
|---|---|---|
| Dashi_Eshiev_Fx | @Dashi_Eshiev_Fx | `fe6722a4-e2c6-45b7-9e43-e89a1879e88d` |
| DashiFx         | @DashiFx         | `9bf347d9-3692-4413-9db5-885e67942c3d` |

The `/bots` page shows the bot list under the **first** card labelled "All spaces" → "Artur FX". Inside the company block, the second card labelled with the bot's telegram handle opens the chat view. **Always verify the bot_id from the URL the browser lands on** — the ID we have may be stale if Chatterfy reassigns.

## Workflow

### 1. Login (one time, then cookies persist in CloakBrowser profile)

```bash
~/.hermes/skills/chip-relay/scripts/chip-relay doctor      # confirm CloakBrowser is up
~/.hermes/skills/chip-relay/scripts/chip-relay open "https://app.chatterfy.ai/signin"
./scripts/cdp_login.py "email@example.com" "password"
```

The login script navigates to `/signin`, fills `#email` and `#password`, clicks the Sign In button, and waits for the URL to change away from `/signin`. **It does NOT handle 2FA** — for accounts with 2FA, log in manually in the CloakBrowser window first, then re-run the scraping scripts. Cookies persist in the profile, so subsequent runs skip login.

### 2. Scrape all chat rows for one bot

```bash
./scripts/cdp_scrape_chats.py <bot_id>
```

This:
- Connects to the running CloakBrowser via CDP (does not start a new browser)
- Navigates to `https://app.chatterfy.ai/bots/<bot_id>/chats`
- Clicks the "All" filter button (defensive — sometimes the page lands on Manual/Auto)
- Scrolls the inner scroll container (overflowY=auto, clientHeight>200) ~50 times, collecting all visible `.cursor-pointer` rows at each step, deduplicating by exact text
- Saves the unique row list to `/tmp/chatterfy_chats_v3_<bot_id[:8]>.json`
- Prints the dedup count to stdout

**Result for Dashi_Eshiev_Fx (328 visible in UI):** 293 unique rows recovered (the 35-row gap is virtual-scroll thrash — not all rows are reachable on the first scroll pass).
**Result for DashiFx (~50 in UI):** 50 unique rows recovered.

### 3. Parse + statistics

```bash
./scripts/chatterfy_stats.py /tmp/chatterfy_chats_v3_<id>.json
```

Parses each row into `{name, tags, time, preview}`, then prints:
- stage histogram
- age histogram
- tag histogram
- funnel: FTM, QUAL, REG, FTD, RD, NO_ANSWER, SPAM counts
- top-20 client names (parsing is rough — first 1-4 words of the leftover string, sometimes the avatar letter sneaks in)
- cross-tab: stage × age
- top segment combinations (multi-tag rows)
- conversions: FTM→FTD, FTM→REG, FTM→RD, dead rate
- writes `/tmp/chatterfy_stats.md` (human-readable) and `/tmp/chatterfy_stats.json` (machine-readable)

The parser relies on a fixed `STAGES + EXTRA` tag list. If Chatterfy adds a new tag, add it to `ALL_TAGS` in `chatterfy_stats.py` and `chatterfy_compare.py` and re-run.

### 4. Side-by-side bot comparison

```bash
./scripts/chatterfy_compare.py
```

Hardcodes the two bot file paths from step 2, prints a markdown comparison table, and writes `/tmp/chatterfy_compare.md` + `/tmp/chatterfy_compare.json`. Edit the `BOTS` dict at the top of the script to point to new files.

### 5. Visualization

```bash
.venv-or-uv pip install matplotlib   # one time
./scripts/chatterfy_viz.py
```

Generates `/tmp/chatterfy_viz.png` (2205×1623, dark theme) with 7 panels: funnel grouped bars, age stacked, dead/alive donut, conversion horizontals, 2 stage pies, top-10 tags diverging. Telegram-acceptable size when downsized to 1200px wide via `sips -Z 1200`.

### 6. Open one chat to read full conversation

```bash
./scripts/cdp_click_chat.py
```

**Important: do not use Playwright's `.click()` for opening a chat — it hangs.** Chatterfy's React listener does not fire on synthetic clicks. Use a `MouseEvent` dispatched via `page.evaluate()` with `bubbles: true, cancelable: true, view: window`, all three of `mousedown`/`mouseup`/`click` events. The first `cursor-pointer` row is the bot itself in the sidebar — start from `nth(1)` or filter by text content.

After click, wait ~8s for the chat-open panel to render, then `body.innerText` will contain the full message history (manager messages + client messages + quoted price tables).

## Pitfalls

1. **Login form is React-rendered** — the page HTML loads instantly but inputs/buttons may not be queryable for ~1-2s. Use `wait_until="networkidle"` plus `await asyncio.sleep(5)` after navigation. The login script already does this.

2. **Virtual scroll is aggressive** — the inner scroll container is not the page-level `window`. You must find it via `overflowY=auto + scrollHeight > clientHeight + 50 + clientHeight > 200` and scroll it directly. `page.mouse.wheel()` does NOT work — it scrolls the window.

3. **`<CloakBrowser's first tab is from a previous session>`** — when you connect via `connect_over_cdp`, the existing chatterfy page is already there. Use that one (filter by `"chatterfy" in pg.url`) — don't open a new tab.

4. **`page.locator('.cursor-pointer').click()` hangs forever** — Chatterfy's row uses a custom event handler. Always dispatch `MouseEvent` via `evaluate`. See step 6.

5. **`stat:rd>293 vs UI:328`** — virtual scroll never finishes a full pass on the first bot. The 35-row gap is recoverable by waiting longer and scrolling more, or by filtering (Manual / Auto buttons) and re-running. For analytics purposes, 293/328 (89%) is enough.

6. **Username regex in stats is loose** — the top-20 names list is rough (often includes a word from the message preview). For a clean names list, open each chat and read the display name from the panel — but that's a separate script.

7. **Telegram image upload times out at >2MB** — after running the viz, downsize with `sips -Z 1200 /tmp/chatterfy_viz.png --out /tmp/chatterfy_viz_1200.png` before sending via `MEDIA:`.

8. **Bot ID is not visible in the UI** — to discover a bot's ID, navigate to `/bots`, click "Open" on a bot, and read `page.url`. The ID is the UUID between `/bots/` and `/chats`.

9. **No public Chatterfy API** — the URL `https://app.chatterfy.ai/api/...` does not exist as a stable endpoint. Even if GraphQL endpoints are visible in the network tab, they require a per-session CSRF token that is hard to reuse from outside the browser.

10. **Account-level `/crm` is 404** — Chatterfy has no account-wide CRM page. CRM is per-bot, lives at `/bots/<id>/chats`. If you land on `/crm` from a referral, the SPA redirects to `/bots`.

## Files

```
scripts/
  cdp_login.py             # fill login form, wait for redirect
  cdp_scrape_chats.py      # scroll-and-collect for one bot
  cdp_click_chat.py        # open one chat via dispatchEvent
  chatterfy_stats.py       # parse + stats for one bot
  chatterfy_compare.py     # side-by-side comparison
  chatterfy_viz.py         # matplotlib visualization
references/
  bots.md                  # verified bot IDs and account structure
```

## Verifying it still works

After any pause > 1 week:
1. `~/.hermes/skills/chip-relay/scripts/chip-relay doctor` — confirm CDP up
2. `~/.hermes/skills/chip-relay/scripts/chip-relay open "https://app.chatterfy.ai/bots"` — should land on the bot list (not `/signin`), proving the cookie is still valid
3. If redirected to `/signin`, re-run `cdp_login.py` with the account email/password
4. Re-run `cdp_scrape_chats.py` on one bot; if row count drops to < 80% of the previous run, Chatterfy may have changed the row markup — diff a recent row against the regex patterns in `chatterfy_stats.py`
