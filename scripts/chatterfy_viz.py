"""Визуализация статистики по двум ботам Chatterfy.

Генерит один PNG-файл с 6 графиками:
1. Воронка обоих ботов (bar grouped)
2. Доли статусов (pie для каждого бота)
3. Возраст чатов (stacked bar)
4. Конверсии (horizontal bars)
5. Доля мёртвых (donut)
6. Теги — топ-10 (horizontal bars)
"""
import json
import re
from collections import Counter
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

# Парсинг (тот же что в chatterfy_compare.py)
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
    return found_tags, time_str

BOTS = {
    "Dashi_Eshiev_Fx": "/tmp/chatterfy_chats_v3_fe6722a4.json",
    "DashiFx":         "/tmp/chatterfy_chats_v3_9bf347d9.json",
}

data = {}
for name, path in BOTS.items():
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    parsed = [parse_row(t) for t in raw if t.strip()]
    stages = Counter(t[0][0] if t[0] else "Без статуса" for t in parsed)
    times = Counter(t[1] or "?" for t in parsed)
    tags = Counter()
    for tags_list, _ in parsed:
        for t in tags_list:
            tags[t] += 1
    data[name] = {"total": len(parsed), "stages": stages, "times": times, "tags": tags}

# === ГРАФИКИ ===
plt.style.use('dark_background')
fig = plt.figure(figsize=(18, 12), facecolor='#0a0a0a')
gs = fig.add_gridspec(3, 3, hspace=0.45, wspace=0.3)

COLORS = {
    "FTD": "#00ff88",
    "FTM": "#00d4ff",
    "REG": "#ffd700",
    "RD":  "#ff6b6b",
    "QUAL":"#c792ea",
    "NO_ANSWER": "#5a5a5a",
    "SPAM": "#3a3a3a",
    "Без статуса": "#222222",
}
BOT1_COLOR = "#00d4ff"  # cyan
BOT2_COLOR = "#ff6b6b"  # coral

# 1. Воронка — grouped bars
ax1 = fig.add_subplot(gs[0, :2])
stages_order = ["FTM", "QUAL", "REG", "FTD", "RD", "NO_ANSWER", "SPAM"]
x = np.arange(len(stages_order))
w = 0.35
v1 = [data["Dashi_Eshiev_Fx"]["stages"].get(s, 0) for s in stages_order]
v2 = [data["DashiFx"]["stages"].get(s, 0) for s in stages_order]
b1 = ax1.bar(x - w/2, v1, w, label="Dashi_Eshiev_Fx (293 чата)", color=BOT1_COLOR, alpha=0.85)
b2 = ax1.bar(x + w/2, v2, w, label="DashiFx (50 чатов)", color=BOT2_COLOR, alpha=0.85)
for bar in list(b1) + list(b2):
    h = bar.get_height()
    if h > 0:
        ax1.text(bar.get_x() + bar.get_width()/2, h + 2, f"{int(h)}",
                 ha='center', va='bottom', fontsize=9, color='white')
ax1.set_xticks(x)
ax1.set_xticklabels(stages_order, rotation=15, color='white')
ax1.set_ylabel("Чатов", color='white')
ax1.set_title("Воронка Chatterfy — оба бота", fontsize=14, color='white', fontweight='bold', pad=15)
ax1.legend(loc='upper right', facecolor='#1a1a1a', edgecolor='#444', labelcolor='white')
ax1.grid(axis='y', alpha=0.2, color='gray')
ax1.set_facecolor('#0a0a0a')
for s in ['top', 'right']: ax1.spines[s].set_visible(False)
for s in ['left', 'bottom']: ax1.spines[s].set_color('#444')

# 2. Возраст чатов (stacked bar)
ax2 = fig.add_subplot(gs[0, 2])
times_order = ["3 months", "2 months", "a month"]
t1 = [data["Dashi_Eshiev_Fx"]["times"].get(t, 0) for t in times_order]
t2 = [data["DashiFx"]["times"].get(t, 0) for t in times_order]
x = np.arange(2)
ax2.bar(x[0], t1[0], color='#ff6b6b', label='3 months', alpha=0.9)
ax2.bar(x[0], t1[1], bottom=t1[0], color='#ffa500', label='2 months', alpha=0.9)
ax2.bar(x[0], t1[2], bottom=t1[0]+t1[1], color='#00d4ff', label='a month', alpha=0.9)
ax2.bar(x[1], t2[0], color='#ff6b6b', alpha=0.9)
ax2.bar(x[1], t2[1], color='#ffa500', alpha=0.9)
ax2.bar(x[1], t2[2], color='#00d4ff', alpha=0.9)
for i, (bot, t) in enumerate(zip(['Dashi_Eshiev_Fx', 'DashiFx'], [t1, t2])):
    total = sum(t)
    for j, (period, c) in enumerate(zip(times_order, t)):
        if c > 0:
            y = sum(t[:j]) + c/2
            ax2.text(i, y, f"{c}\n({100*c/total:.0f}%)", ha='center', va='center',
                     color='white', fontsize=9, fontweight='bold')
ax2.set_xticks(x)
ax2.set_xticklabels(["Dashi_Eshiev_Fx", "DashiFx"], color='white')
ax2.set_ylabel("Чатов", color='white')
ax2.set_title("Возраст чатов", fontsize=13, color='white', fontweight='bold', pad=15)
ax2.legend(loc='upper right', facecolor='#1a1a1a', edgecolor='#444', labelcolor='white', fontsize=8)
ax2.grid(axis='y', alpha=0.2, color='gray')
ax2.set_facecolor('#0a0a0a')
for s in ['top', 'right']: ax2.spines[s].set_visible(False)
for s in ['left', 'bottom']: ax2.spines[s].set_color('#444')

# 3. Donut — мёртвые vs живые (Бот 1)
ax3 = fig.add_subplot(gs[1, 0])
def dead_alive(d):
    dead = d["stages"].get("NO_ANSWER", 0) + d["stages"].get("SPAM", 0)
    return dead, d["total"] - dead
d1 = dead_alive(data["Dashi_Eshiev_Fx"])
d2 = dead_alive(data["DashiFx"])
# Объединённый donut
total_dead = d1[0] + d2[0]
total_alive = d1[1] + d2[1]
sizes = [total_dead, total_alive]
labels = [f"Мёртвые\n{total_dead} ({100*total_dead/(total_dead+total_alive):.1f}%)",
          f"Живые\n{total_alive} ({100*total_alive/(total_dead+total_alive):.1f}%)"]
colors = ['#5a5a5a', '#00ff88']
wedges, texts, autotexts = ax3.pie(sizes, labels=labels, colors=colors,
                                     autopct='', startangle=90,
                                     wedgeprops=dict(width=0.4, edgecolor='#0a0a0a', linewidth=3),
                                     textprops=dict(color='white', fontsize=10, fontweight='bold'))
ax3.text(0, 0, f"{total_dead+total_alive}\nчатов", ha='center', va='center',
         color='white', fontsize=20, fontweight='bold')
ax3.set_title("Мёртвые vs Живые (оба бота)", fontsize=12, color='white', fontweight='bold', pad=15)

# 4. Конверсии (horizontal grouped)
ax4 = fig.add_subplot(gs[1, 1])
conv_labels = ["FTM→FTD", "FTM→REG", "FTM→RD", "Dead rate"]
def conv(bot):
    s = data[bot]["stages"]
    ftm = s.get("FTM", 0) or 1
    return [
        s.get("FTD", 0) / ftm * 100,
        s.get("REG", 0) / ftm * 100,
        s.get("RD", 0) / ftm * 100,
        (s.get("NO_ANSWER", 0) + s.get("SPAM", 0)) / data[bot]["total"] * 100,
    ]
c1 = conv("Dashi_Eshiev_Fx")
c2 = conv("DashiFx")
y = np.arange(len(conv_labels))
ax4.barh(y - 0.2, c1, 0.4, label="Dashi_Eshiev_Fx", color=BOT1_COLOR, alpha=0.85)
ax4.barh(y + 0.2, c2, 0.4, label="DashiFx", color=BOT2_COLOR, alpha=0.85)
for i, (v1, v2) in enumerate(zip(c1, c2)):
    ax4.text(v1 + 2, i - 0.2, f"{v1:.0f}%", va='center', color='white', fontsize=9)
    ax4.text(v2 + 2, i + 0.2, f"{v2:.0f}%", va='center', color='white', fontsize=9)
ax4.set_yticks(y)
ax4.set_yticklabels(conv_labels, color='white')
ax4.set_xlabel("%", color='white')
ax4.set_title("Конверсии", fontsize=13, color='white', fontweight='bold', pad=15)
ax4.legend(loc='lower right', facecolor='#1a1a1a', edgecolor='#444', labelcolor='white', fontsize=8)
ax4.grid(axis='x', alpha=0.2, color='gray')
ax4.set_xlim(0, max(max(c1), max(c2)) * 1.15)
ax4.set_facecolor('#0a0a0a')
for s in ['top', 'right']: ax4.spines[s].set_visible(False)
for s in ['left', 'bottom']: ax4.spines[s].set_color('#444')

# 5. Пирог по статусам — Бот 1
def pie_chart(ax, d, title):
    stages = d["stages"]
    items = [(s, stages.get(s, 0)) for s in STAGES if stages.get(s, 0) > 0]
    if not items: return
    sizes = [c for _, c in items]
    labels = [f"{s}\n{c}" for s, c in items]
    colors = [COLORS.get(s, '#666') for s, _ in items]
    wedges, texts = ax.pie(sizes, labels=labels, colors=colors, startangle=90,
                            wedgeprops=dict(edgecolor='#0a0a0a', linewidth=2),
                            textprops=dict(color='white', fontsize=9))
    ax.set_title(title, fontsize=12, color='white', fontweight='bold', pad=15)

ax5 = fig.add_subplot(gs[1, 2])
pie_chart(ax5, data["Dashi_Eshiev_Fx"], "Бот 1: Dashi_Eshiev_Fx\n293 чата")
ax6 = fig.add_subplot(gs[2, 0])
pie_chart(ax6, data["DashiFx"], "Бот 2: DashiFx\n50 чатов")

# 7. Топ теги — barh
ax7 = fig.add_subplot(gs[2, 1:])
all_tags_combined = Counter()
for bot, d in data.items():
    for t, c in d["tags"].items():
        all_tags_combined[t] += c
top_tags = all_tags_combined.most_common(10)
labels = [t for t, _ in top_tags]
y = np.arange(len(labels))
v1 = [data["Dashi_Eshiev_Fx"]["tags"].get(t, 0) for t in labels]
v2 = [data["DashiFx"]["tags"].get(t, 0) for t in labels]
ax7.barh(y, [-x for x in v1], color=BOT1_COLOR, alpha=0.85, label="Dashi_Eshiev_Fx")
ax7.barh(y, v2, color=BOT2_COLOR, alpha=0.85, label="DashiFx")
for i, (a, b) in enumerate(zip(v1, v2)):
    if a > 0: ax7.text(-a - 2, i, str(a), va='center', ha='right', color='white', fontsize=9)
    if b > 0: ax7.text(b + 2, i, str(b), va='center', ha='left', color='white', fontsize=9)
ax7.set_yticks(y)
ax7.set_yticklabels(labels, color='white', fontsize=10)
ax7.set_xticks([])
ax7.axvline(0, color='#444', linewidth=0.5)
ax7.set_title("Топ-10 тегов (Dashi_Eshiev_Fx ←  |  → DashiFx)", fontsize=13, color='white', fontweight='bold', pad=15)
ax7.legend(loc='lower right', facecolor='#1a1a1a', edgecolor='#444', labelcolor='white')
ax7.set_facecolor('#0a0a0a')
ax7.invert_yaxis()
for s in ['top', 'right', 'bottom']: ax7.spines[s].set_visible(False)
for s in ['left']: ax7.spines[s].set_color('#444')

# Заголовок
fig.suptitle("Chatterfy — аналитика по двум ботам | 343 чата",
             fontsize=18, color='white', fontweight='bold', y=0.995)

out = "/tmp/chatterfy_viz.png"
plt.savefig(out, dpi=150, bbox_inches='tight', facecolor='#0a0a0a')
print(f"saved: {out}")
print(f"size: {Path(out).stat().st_size / 1024:.0f}KB")
