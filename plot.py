# /// script
# dependencies = ["matplotlib"]
# ///
"""Draw results/noise-A.png from results/A.csv: char noise vs word noise, 3 metrics (mean over texts)."""
import csv
from collections import defaultdict
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rows = list(csv.DictReader(open("results/A.csv", encoding="utf-8")))
fig, axes = plt.subplots(1, 2, figsize=(11, 4), sharey=True)
for ax, kind in zip(axes, ["char", "word"]):
    acc = defaultdict(lambda: defaultdict(list))
    for r in rows:
        if r["noise"] in (kind, "none"):
            lvl = float(r["level"])
            acc[lvl]["cosine_sim"].append(float(r["cosine_sim"]))
            acc[lvl]["levenshtein_sim"].append(float(r["levenshtein_sim"]))
            if r["judge_score"]:
                acc[lvl]["judge_score/5"].append(float(r["judge_score"]) / 5)
    xs = sorted(acc)
    for m, style in [("cosine_sim", "o-"), ("levenshtein_sim", "s--"), ("judge_score/5", "^-")]:
        ax.plot([x * 100 for x in xs], [sum(acc[x][m]) / len(acc[x][m]) for x in xs], style, label=m)
    ax.set_title(f"{kind} noise"); ax.set_xlabel("noise level (%)"); ax.set_ylim(0, 1.05); ax.grid(alpha=.3)
axes[0].set_ylabel("score (0-1)"); axes[1].legend()
fig.suptitle("Translation loop quality vs noise (version A, mean over texts)")
fig.tight_layout(); fig.savefig("results/noise-A.png", dpi=150)
print("saved results/noise-A.png")
