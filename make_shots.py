# /// script
# dependencies = ["matplotlib"]
# ///
"""Render the console output of each run as an image for the README."""
import re
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
for v in "AB":
    lines = [l.rstrip() for l in open(f"runs/run-{v}.out", encoding="utf-8") if re.match(r"\[\d+/20\]|saved|\d+ calls", l)]
    lines.sort(key=lambda l: int(re.match(r"\[(\d+)/", l).group(1)) if l.startswith("[") else 99)
    fig = plt.figure(figsize=(8, 0.28 * len(lines) + 0.6), facecolor="#1e1e1e")
    fig.text(0.02, 0.97, f"$ uv run run_loop.py --version {v}", color="#8bc34a", family="monospace", va="top", fontsize=10)
    fig.text(0.02, 0.90, "\n".join(lines), color="#e0e0e0", family="monospace", va="top", fontsize=9)
    fig.savefig(f"screenshots/run-{v}.png", dpi=130, facecolor=fig.get_facecolor())
print("ok")
