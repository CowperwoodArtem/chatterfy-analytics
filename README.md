# chatterfy-analytics

Pull data out of [Chatterfy](https://chatterfy.ai) — a Telegram-bot-management SaaS with no public API — by driving the admin UI through a stealth browser, then parse the DOM and produce funnel stats, manager analysis, and visualizations.

Built on top of [`chip-relay`](https://github.com/CowperwoodArtem/chip-relay) (CloakBrowser + Playwright, anti-detect profile).

## What you get

- A list of every chat row in a bot (name, stage tag, age, last-message preview)
- Stage distribution: FTM, FTD, RD, REG, QUAL, NO_ANSWER, SPAM
- Age distribution: 3 months / 2 months / a month / weeks / days / hours
- Top tags
- Funnel conversions: FTM → FTD, FTM → REG, FTM → RD, dead rate
- Side-by-side bot comparison
- Dark-themed matplotlib visualization (7 panels, one PNG)

## Install

```bash
git clone https://github.com/CowperwoodArtem/chatterfy-analytics
cd chatterfy-analytics
python -m venv .venv
.venv/bin/pip install playwright matplotlib
.venv/bin/playwright install chromium  # or use CloakBrowser via chip-relay
```

## Usage

1. Make sure [`chip-relay`](https://github.com/CowperwoodArtem/chip-relay) is installed and the CloakBrowser is running with a profile logged into Chatterfy. Cookies persist across runs.

2. Scrape all chats from one bot:

```bash
.venv/bin/python scripts/cdp_scrape_chats.py <bot_id>
# -> /tmp/chatterfy_chats_v3_<id>.json
```

3. Get statistics for one bot:

```bash
.venv/bin/python scripts/chatterfy_stats.py /tmp/chatterfy_chats_v3_<id>.json
# -> /tmp/chatterfy_stats.md and /tmp/chatterfy_stats.json
```

4. Compare two bots:

```bash
# Edit BOTS dict in scripts/chatterfy_compare.py to point to your two files
.venv/bin/python scripts/chatterfy_compare.py
# -> /tmp/chatterfy_compare.md
```

5. Generate the visualization:

```bash
.venv/bin/python scripts/chatterfy_viz.py
# -> /tmp/chatterfy_viz.png (2205x1623)
```

## Verified bot IDs

In the `ego_imperium@mail.ru` account (Artur FX company):

| Bot | bot_id |
|---|---|
| @Dashi_Eshiev_Fx | `fe6722a4-e2c6-45b7-9e43-e89a1879e88d` |
| @DashiFx         | `9bf347d9-3692-4413-9db5-885e67942c3d` |

To discover a bot's ID, navigate to `/bots` in Chatterfy, click Open on a bot, and read the URL — the ID is the UUID between `/bots/` and `/chats`.

See [`references/bots.md`](references/bots.md) for the full account structure and observed chat content.

## Files

```
SKILL.md                  — Hermes skill definition (workflow + pitfalls)
references/
  bots.md                 — verified account structure + bot IDs
scripts/
  cdp_login.py            — fill the login form
  cdp_scrape_chats.py     — scroll-and-collect all chat rows for one bot
  cdp_click_chat.py       — open one chat via dispatchEvent (Playwright .click() hangs)
  chatterfy_stats.py      — parse one JSON file into a stats report
  chatterfy_compare.py    — side-by-side stats for two bots
  chatterfy_viz.py        — matplotlib visualization
```

## What Chatterfy does not expose

Confirmed in the live UI, June 2026:

- Numeric Telegram user IDs (only `@username` is visible on the chat row, the numeric ID is in the right panel after clicking)
- Manager name on the chat row
- Public REST or GraphQL API (no `app.chatterfy.ai/api/...` endpoint)
- Account-wide CRM page (`/crm` is 404 — CRM is per-bot)

## License

MIT.
