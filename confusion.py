# /// script
# dependencies = ["matplotlib"]
# ///
"""Join human.csv with A.csv by id. Positive = meaning kept. Two judges: judge agent, cosine>=0.85."""
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

A = list(csv.DictReader(open("results/A.csv", encoding="utf-8")))
H = list(csv.DictReader(open("results/human.csv", encoding="utf-8-sig")))
rows = []
for h in H:
    a = A[int(h["id"])]
    rows.append((h["human_kept"].strip().lower() == "yes",
                 str(a["meaning_preserved"]).lower() == "true",
                 float(a["cosine_sim"]) >= 0.85))
def conf(i):
    tp = sum(r[0] and r[i] for r in rows); fp = sum(not r[0] and r[i] for r in rows)
    fn = sum(r[0] and not r[i] for r in rows); tn = sum(not r[0] and not r[i] for r in rows)
    n = len(rows); d = lambda x, y: x / y if y else 0
    return tp, fp, fn, tn, d(tp + tn, n), d(tp, tp + fp), d(tp, tp + fn)
res = {"judge agent": conf(1), "cosine >= 0.85": conf(2)}
lines = ["              TP FP FN TN acc  prec rec"]
for k, (tp, fp, fn, tn, acc, p, r) in res.items():
    lines.append(f"{k:<14}{tp:>2} {fp:>2} {fn:>2} {tn:>2} {acc:.2f} {p:.2f} {r:.2f}")
better = max(res, key=lambda k: res[k][4])
lines.append(f"\nMore agreement with humans: {better}")
open("results/confusion.md", "w", encoding="utf-8").write("```\n" + "\n".join(lines) + "\n```\n")
print("\n".join(lines))
fig, axes = plt.subplots(1, 2, figsize=(8, 3.6))
for ax, (k, (tp, fp, fn, tn, *_)) in zip(axes, res.items()):
    ax.imshow([[tp, fn], [fp, tn]], cmap="Blues")
    for (y, x), v in {(0, 0): tp, (0, 1): fn, (1, 0): fp, (1, 1): tn}.items():
        ax.text(x, y, v, ha="center", va="center", fontsize=16)
    ax.set_xticks([0, 1], ["pred kept", "pred broken"]); ax.set_yticks([0, 1], ["human kept", "human broken"]); ax.set_title(k)
fig.tight_layout(); fig.savefig("results/confusion.png", dpi=150)
