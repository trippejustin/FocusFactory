"""Statistical analysis for FocusFactory (N = 12, 72 trials).

Reproduces all objective, order-effect, questionnaire Likert, and direct
preference statistics reported in the paper (Tables 1-2 and Section 6).
"""

from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

DATA_DIR = Path(__file__).resolve().parent / "data"
trials = pd.read_csv(DATA_DIR / "all_12_trials.csv")
quest = pd.read_csv(DATA_DIR / "all_12_questionnaires.csv")

assert len(trials) == 72, f"Expected 72 trials, got {len(trials)}"
assert trials["participantId"].nunique() == 12
assert len(quest) == 12, f"Expected 12 questionnaires, got {len(quest)}"

print(f"Trials shape: {trials.shape}, Participants: {trials['participantId'].nunique()}")
print(f"Quest shape: {quest.shape}, Participants: {quest['Assigned participant ID'].nunique()}")

print("\n=== COMPLETION TIME BY COMPLEXITY (N=12, 72 trials) ===")
for comp in ["Low", "Medium", "High"]:
    sub = trials[trials["complexity"] == comp]
    c = sub[sub["interface"] == "Conventional"]["completionTimeSeconds"]
    s = sub[sub["interface"] == "Spatial"]["completionTimeSeconds"]
    diff = c.mean() - s.mean()
    pct = 100 * diff / c.mean()
    piv = sub.pivot(index="participantId", columns="interface", values="completionTimeSeconds")
    t_stat, p_val = stats.ttest_rel(piv["Spatial"], piv["Conventional"])
    _, wp_val = stats.wilcoxon(piv["Spatial"], piv["Conventional"])
    print(
        f"{comp:6s}: Conv={c.mean():.2f} (SD={c.std():.2f}), "
        f"Spat={s.mean():.2f} (SD={s.std():.2f}), "
        f"C-S={diff:+.2f}s ({pct:+.1f}%), t={t_stat:.3f}, p={p_val:.4f}, wilcoxon p={wp_val:.4f}"
    )

c_all = trials[trials["interface"] == "Conventional"]["completionTimeSeconds"]
s_all = trials[trials["interface"] == "Spatial"]["completionTimeSeconds"]
print(
    f"Overall (all 36 vs 36): Conv={c_all.mean():.2f} (SD={c_all.std():.2f}), "
    f"Spat={s_all.mean():.2f} (SD={s_all.std():.2f}), "
    f"C-S={c_all.mean() - s_all.mean():+.2f}s ({100 * (c_all.mean() - s_all.mean()) / c_all.mean():+.1f}%)"
)

print("\n=== PREPARATION VS EXECUTION TIME ===")
for iface in ["Conventional", "Spatial"]:
    sub = trials[trials["interface"] == iface]
    print(
        f"{iface:12s}: prep={sub['preparationSeconds'].mean():.2f} (SD={sub['preparationSeconds'].std():.2f}), "
        f"exec={sub['executionSeconds'].mean():.2f} (SD={sub['executionSeconds'].std():.2f})"
    )

print("\n=== OBJECTIVE METRICS TOTAL COUNTS (36 trials per interface) ===")
count_cols = [
    "permissionChanges", "allowSelections", "askSelections", "avoidSelections",
    "askRequests", "askApprovals", "askDenials", "routeBlocks",
    "robotContaminations", "batteryContaminations", "decontaminations",
    "actionFailures", "pauses", "resumes", "needsHelpEvents", "totalContaminations",
]
for col in count_cols:
    c_sum = trials[trials["interface"] == "Conventional"][col].sum()
    s_sum = trials[trials["interface"] == "Spatial"][col].sum()
    print(
        f"{col:22s}: Conv={c_sum:4d} ({c_sum / 36:.2f}/trial), "
        f"Spat={s_sum:4d} ({s_sum / 36:.2f}/trial), S-C={s_sum - c_sum:+4d}"
    )

print("\n=== PERMISSION CHANGES BY COMPLEXITY ===")
for comp in ["Low", "Medium", "High"]:
    sub = trials[trials["complexity"] == comp]
    c = sub[sub["interface"] == "Conventional"]["permissionChanges"]
    s = sub[sub["interface"] == "Spatial"]["permissionChanges"]
    piv = sub.pivot(index="participantId", columns="interface", values="permissionChanges")
    t_stat, p_val = stats.ttest_rel(piv["Spatial"], piv["Conventional"])
    print(
        f"{comp:6s}: Conv sum={c.sum():2d} (mean={c.mean():.2f}), "
        f"Spat sum={s.sum():2d} (mean={s.mean():.2f}), t={t_stat:.3f}, p={p_val:.4f}"
    )

print("\n=== PARTICIPANT-LEVEL PAIRED T-TESTS (Table 1, df=11) ===")
metric_cols = [
    "completionTimeSeconds", "preparationSeconds", "executionSeconds",
    "permissionChanges", "askRequests", "askApprovals", "askDenials",
    "totalContaminations", "actionFailures", "pauses",
]
p_means = trials.groupby(["participantId", "interface"])[metric_cols].mean().reset_index()

for col in metric_cols:
    piv = p_means.pivot(index="participantId", columns="interface", values=col)
    diff = piv["Spatial"] - piv["Conventional"]
    t_stat, p_val = stats.ttest_rel(piv["Spatial"], piv["Conventional"])
    dz = diff.mean() / diff.std(ddof=1)
    se = diff.std(ddof=1) / np.sqrt(len(diff))
    ci_lo, ci_hi = stats.t.interval(0.95, df=len(diff) - 1, loc=diff.mean(), scale=se)
    try:
        _, wp_val = stats.wilcoxon(piv["Spatial"], piv["Conventional"])
    except ValueError:
        wp_val = np.nan
    s_gt = int((diff > 0).sum())
    s_lt = int((diff < 0).sum())
    ties = int((diff == 0).sum())
    print(
        f"{col:22s}: C={piv['Conventional'].mean():6.2f}, S={piv['Spatial'].mean():6.2f}, "
        f"S-C={diff.mean():+7.2f} [{ci_lo:+.2f}, {ci_hi:+.2f}], "
        f"t={t_stat:+.3f}, p={p_val:.4f}, dz={dz:+.2f}, W_p={wp_val:.4f}, "
        f"S>C={s_gt}/S<C={s_lt}/tie={ties}"
    )

print("\n=== ORDER AND LEARNING EFFECTS ===")
print(trials.groupby("order")["completionTimeSeconds"].agg(["count", "mean", "std"]))
print("\nOrder x Interface:")
print(pd.crosstab(trials["order"], trials["interface"]))

pairs = []
for (pid, comp), grp in trials.groupby(["participantId", "complexity"]):
    s_row = grp[grp["interface"] == "Spatial"].iloc[0]
    c_row = grp[grp["interface"] == "Conventional"].iloc[0]
    order_code = 1 if s_row["order"] == "Second" else -1
    first_t = s_row["completionTimeSeconds"] if s_row["order"] == "First" else c_row["completionTimeSeconds"]
    second_t = s_row["completionTimeSeconds"] if s_row["order"] == "Second" else c_row["completionTimeSeconds"]
    pairs.append({
        "pid": pid,
        "complexity": comp,
        "s_minus_c": s_row["completionTimeSeconds"] - c_row["completionTimeSeconds"],
        "order_code": order_code,
        "second_faster": second_t < first_t,
        "first_t": first_t,
        "second_t": second_t,
        "s_minus_c_perm": s_row["permissionChanges"] - c_row["permissionChanges"],
        "s_minus_c_prep": s_row["preparationSeconds"] - c_row["preparationSeconds"],
        "s_minus_c_exec": s_row["executionSeconds"] - c_row["executionSeconds"],
    })
pairs_df = pd.DataFrame(pairs)
print(f"Second interface faster in {pairs_df['second_faster'].sum()} / {len(pairs_df)} matched pairs")
print(
    f"Mean 1st={pairs_df['first_t'].mean():.2f}s (SD={pairs_df['first_t'].std():.2f}), "
    f"2nd={pairs_df['second_t'].mean():.2f}s (SD={pairs_df['second_t'].std():.2f}), "
    f"reduction={100 * (pairs_df['first_t'].mean() - pairs_df['second_t'].mean()) / pairs_df['first_t'].mean():.1f}%"
)

for target in ["s_minus_c", "s_minus_c_prep", "s_minus_c_exec", "s_minus_c_perm"]:
    X = np.column_stack([np.ones(len(pairs_df)), pairs_df["order_code"].values])
    y = pairs_df[target].values
    beta, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
    m_pos = pairs_df[pairs_df["order_code"] == 1][target].mean()
    m_neg = pairs_df[pairs_df["order_code"] == -1][target].mean()
    print(
        f"Order-adjusted {target:15s}: balanced_est (b0)={beta[0]:+.2f}, order_coef (b1)={beta[1]:+.2f} | "
        f"S-2nd mean={m_pos:+.2f} (n={(pairs_df['order_code'] == 1).sum()}), "
        f"S-1st mean={m_neg:+.2f} (n={(pairs_df['order_code'] == -1).sum()})"
    )

print("\n=== QUESTIONNAIRE LIKERT RATINGS (Table 2, N=12, 1-7 scale) ===")
likert_items = [
    ("Ease of use", "Spatial: I found the interface easy to use.", "Conventional: I found the interface easy to use."),
    ("Permission ID", "Spatial: I could easily identify which regions the agent was permitted to enter.", "Conventional: I could easily identify which regions the agent was permitted to enter."),
    ("Understood restrictions", "Spatial: I understood the restrictions placed on the agent.", "Conventional: I understood the restrictions placed on the agent."),
    ("Perceived control", "Spatial: I felt in control of the autonomous agent.", "Conventional: I felt in control of the autonomous agent."),
    ("Decision confidence", "Spatial: I was confident in my permission decisions.", "Conventional: I was confident in my permission decisions."),
    ("Hazard management", "Spatial: I could effectively manage environmental hazards.", "Conventional: I could effectively manage environmental hazards."),
    ("Mental effort (lower=better)", "Spatial: Supervising the agent required significant mental effort.", "Conventional: Supervising the agent required significant mental effort."),
    ("Complexity manageability", "Spatial: The interface remained manageable as task complexity increased.", "Conventional: The interface remained manageable as task complexity increased."),
]
for label, s_col, c_col in likert_items:
    s_v = quest[s_col].astype(float)
    c_v = quest[c_col].astype(float)
    diff = s_v - c_v
    t_stat, p_val = stats.ttest_rel(s_v, c_v)
    try:
        _, wp_val = stats.wilcoxon(s_v, c_v)
    except ValueError:
        wp_val = np.nan
    print(
        f"{label:28s}: Spat={s_v.mean():.2f} (SD={s_v.std():.2f}, med={s_v.median():.1f}), "
        f"Conv={c_v.mean():.2f} (SD={c_v.std():.2f}, med={c_v.median():.1f}), "
        f"S-C={diff.mean():+.2f}, t={t_stat:+.3f}, p={p_val:.4f}, W_p={wp_val:.4f}"
    )

print("\n=== QUESTIONNAIRE DIRECT COMPARISONS (Figure 2, N=12) ===")
comp_cols = [
    "Which interface did you prefer overall?",
    "Which interface was easier to use?",
    "Which interface gave you a greater sense of control?",
    "Which interface was more effective during complex tasks?",
    "Which interface required less mental effort?",
]
for col in comp_cols:
    vc = quest[col].value_counts()
    print(col)
    for k, v in vc.items():
        print(f"   {k:15s}: {v:2d}/12 ({100 * v / 12:.1f}%)")

print("\n=== PARTICIPANT BACKGROUND (N=12) ===")
print("Gaming frequency:", quest["How frequently do you play video games?"].value_counts().to_dict())
ai_fam = quest["How familiar are you with AI-powered systems?"].astype(float)
print(f"AI familiarity (1-7): mean={ai_fam.mean():.2f}, SD={ai_fam.std():.2f}, range={int(ai_fam.min())}-{int(ai_fam.max())}")
