# Verified Chatterfy account + bot structure

Captured 2026-06-03 from `ego_imperium@mail.ru`.

## Account

- **Login:** `ego_imperium@mail.ru`
- **URL:** `https://app.chatterfy.ai/signin`
- **Company / Space:** Artur FX
- **Balance:** $53.33 (top-up warning visible on `/bots`)
- **Plan features seen:** Beta badge in UI
- **2FA:** None observed on the login form

## Bots in this account

| Handle | bot_id | chats in UI | last activity |
|---|---|---:|---|
| @Dashi_Eshiev_Fx | `fe6722a4-e2c6-45b7-9e43-e89a1879e88d` | 328 | 2-3 months ago (mostly 2 months) |
| @DashiFx         | `9bf347d9-3692-4413-9db5-885e67942c3d` | ~50 | a month ago |

Both bots point to the same company (Artur FX). Different bot_ids, different chat lists.

## Layout of the admin UI

```
/                                       — landing → /bots
/signin                                 — login form (email + password)
/bots                                   — list of companies + bots under "All spaces"
/tracker                                — Tracker: Net Subscribes, Sub To Dia, Dia To Reg, Reg To FD, FD, RD
                                          (13 metrics, all return "No data found" in this account)
/crm                                    — 404 (CRM is per-bot, not account-wide)
/channels                               — channel list (no data in this account)
/companies                              — company list (1 row: Artur FX)
/bots/<id>/chats                        — main chat list (virtual scroll, ~328 rows for Dashi_Eshiev_Fx)
/bots/<id>/users                        — users list (separate from chats)
/bots/<id>/settings                     — bot settings
/bots/<id>/flows                        — flow editor
/bots/<id>/logs                         — webhook + event logs
/bots/<id>/statistics                   — analytics
/bots/<id>/mailing                      — mailing / broadcasts
```

## Sidebar order inside a bot

```
Dashi Eshiev FX              ← bot header (opens /bots/<id>/chats)
Messenger                    ← /bots/<id>/chats  (the chat list)
Users                        ← /bots/<id>/users
Mailings                     ← /bots/<id>/mailing
Bot Settings                 ← /bots/<id>/settings
Flow Settings                ← /bots/<id>/flows
Logs                         ← /bots/<id>/logs
Analytics                    ← /bots/<id>/statistics
```

## Chat list filters (the button row)

The "All / Manual / Auto / Ignore / Waiting / Blocked / Error / Stopped / Finished" buttons are tabs in the right pane of `/bots/<id>/chats`. Counts shown next to each label (e.g. `All328`):

- All: 328 (Dashi_Eshiev_Fx)
- Manual: 73 — chats a manager is actively in
- Auto: 255 — bot-only conversations
- Ignore: 3
- Waiting, Blocked, Error, Stopped, Finished: 0 each

## Top managers observed in chat previews

These are first-name/last-name pairs that appear in message text. Not a manager registry, just context for tone-of-voice training:

- Алексей Мельник (FTM)
- Максим Лысов (FTM)
- Руслан Дмитрук (REG) — title: "💰 Финансовый архитектор"
- Алексей Кокорин (FTM)
- Матвей Рудаков (RD)
- Yevhen
- Ff8xchipo
- Даниил (assistant, opens new chats with "Меня зовут Даниил, я ассистент в команде Даши")

## Price template (verbatim, from the Юра chat)

```
$105 — 1 month in closed community + personal curator
$260 — 2 months
$510 — 3 months
$820 — unlimited VIP
```

This is the standard follow-up message after a client signals intent to deposit.

## Anti-bot fingerprint

CloakBrowser (chip-relay) passes the Chatterfy anti-bot without triggering Cloudflare Turnstile or any visible CAPTCHA. User-Agent is faked to a recent Windows Chrome build. No rate-limiting observed during a single scraping session (293 rows in ~2 minutes).
