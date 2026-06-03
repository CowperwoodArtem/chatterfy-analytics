"""Сравнительная статистика по двум ботам Chatterfy."""
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

STAGES = ["FTD", "FTM", "REG", "RD", "QUAL", "NO_ANSWER", "SPAM"]
EXTRA = [
    "SET RD", "Открутить объем", "Зарегистрированный", "Бот подключен",
    "Ждем перерегу", "RD_Есть депозит на втором брокере",
    "RD_Определение потребностей", "Viskas Premium [CRYPTO]",
]
TIMES = ["3 months", "2 months", "a month", "weeks", "days", "hours"]
ALL_TAGS = STAGES + EXTRA

def parse_row(text):
    rest = text
    time_str = ""
    for t in TIMES:
        if re.search(re.escape(t), rest, re.IGNORECASE):
            time_str = t
            rest = re.sub(re.escape(t), " ", rest, flags=re.IGNORECASE)
            break
    found_tags = []
    for tag in ALL_TAGS:
        if tag in rest:
            found_tags.append(tag)
            rest = rest.replace(tag, " ")
    return {"tags": found_tags, "time": time_str}

BOTS = {
    "Dashi_Eshiev_Fx (fe6722a4...)": "/tmp/chatterfy_chats_v3_fe6722a4.json",
    "DashiFx (9bf347d9...)":          "/tmp/chatterfy_chats_v3_9bf347d9.json",
}

summary = {}
for name, path in BOTS.items():
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    parsed = [parse_row(t) for t in raw if t.strip()]
    stage_c = Counter(p["tags"][0] if p["tags"] else "Без статуса" for p in parsed)
    time_c = Counter(p["time"] or "?" for p in parsed)
    tag_c = Counter()
    for p in parsed:
        for t in p["tags"]:
            tag_c[t] += 1
    summary[name] = {
        "total": len(parsed),
        "stages": stage_c,
        "times": time_c,
        "tags": tag_c,
    }

# Маркдаун отчёт
md = ["# Chatterfy — сравнительная статистика по двум ботам\n"]
md.append("| Метрика | Dashi_Eshiev_Fx | DashiFx |")
md.append("|---|---:|---:|")
md.append(f"| **Чатов спарсили** | {summary['Dashi_Eshiev_Fx (fe6722a4...)']['total']} | {summary['DashiFx (9bf347d9...)']['total']} |")
md.append(f"| **В списке (UI)** | 328 | ~50 |")
md.append("")

md.append("\n## Воронка\n")
md.append("| Стадия | Dashi_Eshiev_Fx | % | DashiFx | % |")
md.append("|---|---:|---:|---:|---:|")
all_stages = STAGES + ["Без статуса"]
for s in all_stages:
    c1 = summary["Dashi_Eshiev_Fx (fe6722a4...)"]["stages"].get(s, 0)
    c2 = summary["DashiFx (9bf347d9...)"]["stages"].get(s, 0)
    t1 = summary["Dashi_Eshiev_Fx (fe6722a4...)"]["total"]
    t2 = summary["DashiFx (9bf347d9...)"]["total"]
    md.append(f"| {s} | {c1} | {100*c1/t1:.1f}% | {c2} | {100*c2/t2:.1f}% |")

md.append("\n## Возраст чатов\n")
md.append("| Период | Dashi_Eshiev_Fx | DashiFx |")
md.append("|---|---:|---:|")
for t in ["3 months", "2 months", "a month", "weeks", "days", "hours", "?"]:
    c1 = summary["Dashi_Eshiev_Fx (fe6722a4...)"]["times"].get(t, 0)
    c2 = summary["DashiFx (9bf347d9...)"]["times"].get(t, 0)
    if c1 or c2:
        md.append(f"| {t} | {c1} | {c2} |")

md.append("\n## Все теги\n")
md.append("| Тег | Dashi_Eshiev_Fx | DashiFx |")
md.append("|---|---:|---:|")
all_tags = sorted(set(list(summary["Dashi_Eshiev_Fx (fe6722a4...)"]["tags"].keys()) +
                       list(summary["DashiFx (9bf347d9...)"]["tags"].keys())),
                  key=lambda x: -max(summary["Dashi_Eshiev_Fx (fe6722a4...)"]["tags"].get(x, 0),
                                      summary["DashiFx (9bf347d9...)"]["tags"].get(x, 0)))
for t in all_tags:
    c1 = summary["Dashi_Eshiev_Fx (fe6722a4...)"]["tags"].get(t, 0)
    c2 = summary["DashiFx (9bf347d9...)"]["tags"].get(t, 0)
    md.append(f"| {t} | {c1} | {c2} |")

md.append("\n## Конверсии\n")
md.append("| Метрика | Dashi_Eshiev_Fx | DashiFx |")
md.append("|---|---:|---:|")
for bot, label in [("Dashi_Eshiev_Fx (fe6722a4...)", "Dashi_Eshiev_Fx"),
                    ("DashiFx (9bf347d9...)", "DashiFx")]:
    s = summary[bot]["stages"]
    ftm = s.get("FTM", 0); ftd = s.get("FTD", 0); reg = s.get("REG", 0); rd = s.get("RD", 0)
md.append("| FTM → FTD | " + " | ".join(
    f"{summary[b]['stages'].get('FTD',0)/summary[b]['stages'].get('FTM',1)*100:.1f}%"
    for b in ["Dashi_Eshiev_Fx (fe6722a4...)", "DashiFx (9bf347d9...)"]
) + " |")
md.append("| FTM → REG | " + " | ".join(
    f"{summary[b]['stages'].get('REG',0)/summary[b]['stages'].get('FTM',1)*100:.1f}%"
    for b in ["Dashi_Eshiev_Fx (fe6722a4...)", "DashiFx (9bf347d9...)"]
) + " |")
md.append("| FTM → RD  | " + " | ".join(
    f"{summary[b]['stages'].get('RD',0)/summary[b]['stages'].get('FTM',1)*100:.1f}%"
    for b in ["Dashi_Eshiev_Fx (fe6722a4...)", "DashiFx (9bf347d9...)"]
) + " |")
md.append("| Доля мёртвых (NO_ANSWER+SPAM) | " + " | ".join(
    f"{(summary[b]['stages'].get('NO_ANSWER',0)+summary[b]['stages'].get('SPAM',0))/summary[b]['total']*100:.1f}%"
    for b in ["Dashi_Eshiev_Fx (fe6722a4...)", "DashiFx (9bf347d9...)"]
) + " |")

md.append("\n## Главные выводы\n")
md.append("- **DashiFx** — основной рабочий бот. Свежая база (a month), 0 NO_ANSWER, RD 44% — это золотая группа. 50 чатов.")
md.append("- **Dashi_Eshiev_Fx** — старая база (2-3 months ago), 36% NO_ANSWER, 17% SPAM. 293 чата. Нужна реактивация рассылкой.")
md.append("- **В обоих ботах** последняя активность — месяц назад. Сейчас лидов 0.")
md.append("- **FTM→FTD конверсия:** 72% (Бот 1) vs 6% (Бот 2) — у Bot 1 цифра искажена малым числом FTM (25), у Bot 2 всего 16 FTM и 1 FTD.")
md.append("- **Бот 2 — 22 RD из 50 чатов** (44%) — это постоянные клиенты с повторными депозитами, главный актив Ростислава.")

Path("/tmp/chatterfy_compare.md").write_text("\n".join(md), encoding="utf-8")
Path("/tmp/chatterfy_compare.json").write_text(
    json.dumps({k: {"total": v["total"],
                     "stages": dict(v["stages"]),
                     "times": dict(v["times"]),
                     "tags": dict(v["tags"])} for k, v in summary.items()},
                ensure_ascii=False, indent=2), encoding="utf-8")
print(f"saved: /tmp/chatterfy_compare.md, /tmp/chatterfy_compare.json")
print()
print("--- compare.md ---")
print("\n".join(md))
