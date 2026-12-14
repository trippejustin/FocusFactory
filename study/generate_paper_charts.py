"""Generate publication figures for FocusFactory (Figures 1 and 2 in paper).

Reads study/data/all_12_trials.csv and study/data/all_12_questionnaires.csv and
writes fig_completion_time.{png,pdf} and fig_preferences.{png,pdf} to
study/figures/.
"""

from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUT_DIR = BASE_DIR / "figures"
OUT_DIR.mkdir(parents=True, exist_ok=True)

trials = pd.read_csv(DATA_DIR / "all_12_trials.csv")
quest = pd.read_csv(DATA_DIR / "all_12_questionnaires.csv")
n_participants = len(quest)

# High-contrast, colorblind-safe white-background publication palette
BG = "#FFFFFF"
TXT = "#1A1E24"
MUTED = "#4B5563"
GRID = "#E5E7EB"
AXIS = "#9CA3AF"
SPAT = "#1B8A6B"   # Emerald/teal
CONV = "#3B73B9"   # Steel blue
EQ = "#9CA3AF"     # Neutral slate gray

plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["Arial", "DejaVu Sans"]
plt.rcParams["axes.linewidth"] = 0.8

# ==========================================================
# FIGURE 1: Completion Time by Complexity (Single-column width)
# ==========================================================
fig, ax = plt.subplots(figsize=(4.4, 2.85), dpi=300)
fig.patch.set_facecolor(BG)
ax.set_facecolor(BG)

comps = ["Low", "Medium", "High"]
s_means, s_ses, c_means, c_ses = [], [], [], []
for comp in comps:
    sub = trials[trials["complexity"] == comp]
    s_vals = sub[sub["interface"] == "Spatial"]["completionTimeSeconds"]
    c_vals = sub[sub["interface"] == "Conventional"]["completionTimeSeconds"]
    s_means.append(s_vals.mean())
    s_ses.append(s_vals.std(ddof=1) / np.sqrt(len(s_vals)))
    c_means.append(c_vals.mean())
    c_ses.append(c_vals.std(ddof=1) / np.sqrt(len(c_vals)))

x = np.arange(len(comps))
w = 0.34

b1 = ax.bar(
    x - w / 2 - 0.015, s_means, w, yerr=s_ses, capsize=3.5,
    color=SPAT, label="Spatial",
    error_kw=dict(ecolor="#111827", lw=1.0, capthick=1.0), zorder=3,
)
b2 = ax.bar(
    x + w / 2 + 0.015, c_means, w, yerr=c_ses, capsize=3.5,
    color=CONV, label="Conventional",
    error_kw=dict(ecolor="#111827", lw=1.0, capthick=1.0), zorder=3,
)

for bars, ses in [(b1, s_ses), (b2, c_ses)]:
    for bar, se in zip(bars, ses):
        h = bar.get_height()
        ax.text(
            bar.get_x() + bar.get_width() / 2, h + se + 4.0, f"{h:.1f}s",
            ha="center", va="bottom", color=TXT, fontsize=8.5, fontweight="bold",
        )

ax.set_xticks(x)
ax.set_xticklabels(
    ["Low\n(1 delivery)", "Medium\n(Dynamic)", "High\n(2 deliveries)"],
    color=TXT, fontsize=8.8,
)
ax.set_ylabel("Mean completion time (s)", color=TXT, fontsize=8.8, labelpad=5)
ax.set_ylim(0, 190)
ax.set_yticks([0, 40, 80, 120, 160])
ax.tick_params(axis="y", colors=MUTED, labelsize=8.2, length=0)
ax.tick_params(axis="x", length=0, pad=5)
ax.yaxis.grid(True, color=GRID, linestyle="--", linewidth=0.7, zorder=0)
ax.set_axisbelow(True)

for spine in ["top", "right"]:
    ax.spines[spine].set_visible(False)
ax.spines["left"].set_color(AXIS)
ax.spines["bottom"].set_color(AXIS)

leg = ax.legend(
    loc="upper left", frameon=False, fontsize=8.8, ncol=2,
    handlelength=1.1, handletextpad=0.45, columnspacing=1.2,
)
for text in leg.get_texts():
    text.set_color(TXT)

plt.tight_layout()
plt.savefig(OUT_DIR / "fig_completion_time.png", dpi=300, facecolor=BG)
plt.savefig(OUT_DIR / "fig_completion_time.pdf", facecolor=BG)
plt.close()

# ==========================================================
# FIGURE 2: Direct Interface Preferences (Single-column width)
# ==========================================================
pref_questions = [
    ("Less mental effort", "Which interface required less mental effort?"),
    ("Easier to use", "Which interface was easier to use?"),
    ("Preferred overall", "Which interface did you prefer overall?"),
    ("Complex tasks", "Which interface was more effective during complex tasks?"),
    ("Sense of control", "Which interface gave you a greater sense of control?"),
][::-1]

items = []
for label, col in pref_questions:
    vc = quest[col].value_counts()
    s_n = int(vc.get("Spatial", 0))
    c_n = int(vc.get("Conventional", 0))
    e_n = int(n_participants - s_n - c_n)
    assert s_n + e_n + c_n == n_participants
    items.append((label, s_n, e_n, c_n))

fig, ax = plt.subplots(figsize=(4.6, 2.35), dpi=300)
fig.patch.set_facecolor(BG)
ax.set_facecolor(BG)

labels = [it[0] for it in items]
s_cnt = np.array([it[1] for it in items])
e_cnt = np.array([it[2] for it in items])
c_cnt = np.array([it[3] for it in items])

y = np.arange(len(items))
bh = 0.56

ax.barh(y, s_cnt, height=bh, color=SPAT, label="Spatial", zorder=3)
ax.barh(y, e_cnt, left=s_cnt, height=bh, color=EQ, label="Equal / None", zorder=3)
ax.barh(y, c_cnt, left=s_cnt + e_cnt, height=bh, color=CONV, label="Conventional", zorder=3)

for i in range(len(items)):
    if s_cnt[i] > 0:
        ax.text(
            s_cnt[i] / 2, y[i], f"{s_cnt[i]}", ha="center", va="center",
            color="#FFFFFF", fontsize=8.5, fontweight="bold", zorder=4,
        )
    if e_cnt[i] > 0:
        ax.text(
            s_cnt[i] + e_cnt[i] / 2, y[i], f"{e_cnt[i]}", ha="center", va="center",
            color="#FFFFFF", fontsize=8.0, fontweight="bold", zorder=4,
        )
    if c_cnt[i] > 0:
        ax.text(
            s_cnt[i] + e_cnt[i] + c_cnt[i] / 2, y[i], f"{c_cnt[i]}", ha="center", va="center",
            color="#FFFFFF", fontsize=8.5, fontweight="bold", zorder=4,
        )
    pct = int(round(100 * s_cnt[i] / n_participants))
    ax.text(
        n_participants + 0.35, y[i], f"{pct}%", ha="left", va="center",
        color=SPAT, fontsize=8.5, fontweight="bold",
    )

ax.set_yticks(y)
ax.set_yticklabels(labels, color=TXT, fontsize=8.6)
ax.set_xlim(0, n_participants + 2.0)
ax.set_xticks([0, 3, 6, 9, 12])
ax.tick_params(axis="x", colors=MUTED, labelsize=8.0)
ax.tick_params(axis="y", length=0, pad=5)
ax.set_xlabel(f"Participant count (N = {n_participants})", color=MUTED, fontsize=8.2, labelpad=4)

for spine in ["top", "right", "left"]:
    ax.spines[spine].set_visible(False)
ax.spines["bottom"].set_color(AXIS)
ax.spines["bottom"].set_bounds(0, n_participants)

leg = ax.legend(
    loc="upper left", bbox_to_anchor=(-0.02, 1.18), ncol=3, frameon=False,
    fontsize=8.2, handlelength=1.0, handletextpad=0.35, columnspacing=0.9,
)
for text in leg.get_texts():
    text.set_color(TXT)

plt.tight_layout()
plt.savefig(OUT_DIR / "fig_preferences.png", dpi=300, facecolor=BG)
plt.savefig(OUT_DIR / "fig_preferences.pdf", facecolor=BG)
plt.close()

print(f"Generated figures in {OUT_DIR}")
