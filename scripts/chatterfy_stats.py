"""Статистика по 293 чатам из Chatterfy — v2 с правильным парсером."""
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

import sys as _sys
IN_PATH = _sys.argv[1] if len(_sys.argv) > 1 else "/tmp/chatterfy_chats_v3_fe6722a4.json"
OUT_JSON = "/tmp/chatterfy_stats.json"
OUT_MD = "/tmp/chatterfy_stats.md"

raw = json.loads(Path(IN_PATH).read_text(encoding="utf-8"))
print(f"raw: {len(raw)}")

# === ТЕГИ (все что Chatterfy вставляет) ===
# Стадии воронки
STAGES = ["FTD", "FTM", "REG", "RD", "QUAL", "NO_ANSWER", "SPAM"]
# Доп.теги
EXTRA = [
    "SET RD", "Откручить объем", "Зарегистрированный", "Бот подключен",
    "Ждем перерегу", "RD_Есть депозит на втором брокере",
    "RD_Определение потребностей", "Viskas Premium [CRYPTO]",
]
# Время — точные подстроки (в любом регистре)
TIMES = ["3 months", "2 months", "a month", "weeks", "days", "hours", "yesterday", "today"]

ALL_TAGS = STAGES + EXTRA

def parse_row(text):
    """Разбирает строку формата: Имя+Тег+Тег+Время+Превью+ДопТеги
    Возвращает {name, tags, time, preview, name_is_manager}
    """
    rest = text
    # 1. Вытащим время (самое длинное совпадение первым)
    time_str = ""
    for t in TIMES:
        # "3 months" или "a month" могут идти слитно с предыдущим словом
        pat = re.escape(t)
        m = re.search(pat, rest, re.IGNORECASE)
        if m:
            time_str = t
            rest = rest[:m.start()] + " " + rest[m.end():]
            break

    # 2. Вытащим все теги
    found_tags = []
    for tag in ALL_TAGS:
        # ищем с границей слова
        if tag in rest:
            found_tags.append(tag)
            rest = rest.replace(tag, " ")

    # 3. Имя — это то что осталось в начале, до длинного превью
    # Эвристика: имя = первая "фраза" до превью. Превью обычно длинное (>30 символов с пробелами)
    # Возьмём первые 1-5 слов
    rest = re.sub(r"\s+", " ", rest).strip()
    # Имя: первые 1-4 слова (если первый токен — 1 буква, то это аватар, имя = следующее слово)
    tokens = rest.split(" ")
    if not tokens:
        return {"name": "?", "tags": found_tags, "time": time_str, "preview": ""}
    # Аватар: первая 1-2 буквы (часто заглавная кириллица)
    name_parts = []
    if re.match(r"^[A-ZА-Я]$", tokens[0]):
        # это аватар, имя = tokens[1]
        if len(tokens) > 1:
            name_parts.append(tokens[1])
            rest_preview = " ".join(tokens[2:])
        else:
            rest_preview = ""
    else:
        # имя может быть 1-3 слова (например "Алексей Мельник", "Dashi Eshiev FX", "Viskas Premium")
        for i, t in enumerate(tokens[:5]):
            if t in STAGES or t in EXTRA or t.lower() in [x.lower() for x in TIMES]:
                break
            # Если токен длинный и похож на сообщение (содержит точку/запятую/длинный текст) — стоп
            if len(t) > 25 and re.search(r"[а-яёa-z]{8,}", t) and re.search(r"\?|!|\.|,", t):
                break
            name_parts.append(t)
        rest_preview = " ".join(tokens[len(name_parts):])
    name = " ".join(name_parts) if name_parts else tokens[0]

    return {
        "name": name[:50],
        "tags": found_tags,
        "time": time_str,
        "preview": rest_preview[:200].strip()
    }

parsed = [parse_row(t) for t in raw if t.strip()]
total = len(parsed)
print(f"parsed: {total}")

# === СТАТИСТИКА ===
print("\n=== STAGES (главный статус) ===")
stage_counter = Counter()
for p in parsed:
    main = p["tags"][0] if p["tags"] else "Без статуса"
    stage_counter[main] += 1
for s, c in stage_counter.most_common():
    print(f"  {s:35s} {c:4d}  ({100*c/total:5.1f}%)")

print("\n=== TIME ===")
time_counter = Counter(p["time"] or "?" for p in parsed)
for s, c in time_counter.most_common():
    print(f"  {s:20s} {c:4d}")

print("\n=== ALL TAGS ===")
tag_counter = Counter()
for p in parsed:
    for t in p["tags"]:
        tag_counter[t] += 1
for s, c in tag_counter.most_common():
    print(f"  {s:50s} {c:4d}")

# Воронка
def f(stage): return stage_counter.get(stage, 0)
ftm = f("FTM"); ftd = f("FTD"); reg = f("REG"); rd = f("RD")
qual = f("QUAL"); no_ans = f("NO_ANSWER"); spam = f("SPAM")
print("\n=== FUNNEL ===")
print(f"  FTM: {ftm}    QUAL: {qual}    REG: {reg}    FTD: {ftd}    RD: {rd}    NO_ANSWER: {no_ans}    SPAM: {spam}")
if ftd and ftm:
    print(f"  FTM→FTD conversion: {ftd/ftm*100:.1f}%")
if reg and ftm:
    print(f"  FTM→REG conversion: {reg/ftm*100:.1f}%")

# Топ имен
print("\n=== TOP 20 клиентов ===")
name_counter = Counter(p["name"] for p in parsed)
for n, c in name_counter.most_common(20):
    print(f"  {n:30s} {c}")

# Кросс-таб
print("\n=== CROSS: STAGE x TIME ===")
cross = defaultdict(Counter)
for p in parsed:
    main = p["tags"][0] if p["tags"] else "Без статуса"
    cross[main][p["time"] or "?"] += 1
times = ["3 months", "2 months", "a month", "weeks", "days", "hours", "?"]
print(f"  {'Stage':30s} " + " ".join(f"{t:12s}" for t in times))
for stage in stage_counter:
    row = [f"{stage:30s}"]
    for t in times:
        c = cross[stage].get(t, 0)
        row.append(f"{c:12d}")
    print("  " + " ".join(row))

# Сегменты по комбинациям тегов
print("\n=== SEGMENTS (комбинации тегов) ===")
seg_counter = Counter()
for p in parsed:
    if p["tags"]:
        seg = " + ".join(p["tags"])
        seg_counter[seg] += 1
for s, c in seg_counter.most_common(15):
    print(f"  {s:60s} {c}")

# === MARKDOWN ===
md = []
md.append("# Chatterfy — статистика по чатам\n")
md.append(f"**Бот:** Dashi_Eshiev_Fx (`fe6722a4...`)  ")
md.append(f"**Всего диалогов в списке:** 328 → распарсили: {total}  ")
md.append(f"**Источник:** `/bots/{...}/chats` (фильтр All)  ")
md.append(f"**Данные:** 293 уникальных чата из виртуального скролла\n")

md.append("\n## Воронка (по главному статусу)\n")
md.append("| Статус | Кол-во | % |")
md.append("|---|---:|---:|")
for s, c in stage_counter.most_common():
    md.append(f"| {s} | {c} | {100*c/total:.1f}% |")
md.append("")
if ftd or reg or rd:
    if ftm and ftd:
        md.append(f"**Конверсия FTM → FTD:** {ftd/ftm*100:.1f}% ({ftd} из {ftm})  ")
    if ftm and reg:
        md.append(f"**Конверсия FTM → REG:** {reg/ftm*100:.1f}% ({reg} из {ftm})  ")

md.append("\n## Возраст чатов (по последнему сообщению)\n")
md.append("| Период | Кол-во |")
md.append("|---|---:|")
for s, c in time_counter.most_common():
    md.append(f"| {s} | {c} |")

md.append("\n## Все теги (частота)\n")
md.append("| Тег | Кол-во чатов |")
md.append("|---|---:|")
for s, c in tag_counter.most_common():
    md.append(f"| {s} | {c} |")

md.append("\n## Топ-20 клиентов (по упоминанию)\n")
md.append("| Имя | Кол-во |")
md.append("|---|---:|")
for n, c in name_counter.most_common(20):
    md.append(f"| {n} | {c} |")

md.append("\n## Кросс-таб: Статус × Возраст\n")
md.append("| Статус | " + " | ".join(times) + " |")
md.append("|---" + "|---:" * len(times) + "|")
for stage in stage_counter:
    row = [stage]
    for t in times:
        c = cross[stage].get(t, 0)
        row.append(str(c) if c else "—")
    md.append("| " + " | ".join(row) + " |")

md.append("\n## Сегменты (комбинации тегов)\n")
md.append("| Теги | Кол-во |")
md.append("|---|---:|")
for s, c in seg_counter.most_common(15):
    md.append(f"| {s} | {c} |")

# Сохраняем
Path(OUT_JSON).write_text(json.dumps({
    "total": total,
    "stages": dict(stage_counter),
    "time": dict(time_counter),
    "tags": dict(tag_counter),
    "top_names": name_counter.most_common(20),
    "segments": dict(seg_counter),
    "cross_stage_time": {s: dict(c) for s, c in cross.items()},
    "parsed_sample": parsed[:10],
}, ensure_ascii=False, indent=2), encoding="utf-8")
Path(OUT_MD).write_text("\n".join(md), encoding="utf-8")
print(f"\nsaved: {OUT_JSON}, {OUT_MD}")
