"""H0: version B is not better than A. Paired permutation test (sign flips), 10,000 flips, seed 0, one-sided."""
import csv, random, statistics as st

def load(p):
    return {(r["text"], r["noise"], r["level"]): r for r in csv.DictReader(open(p, encoding="utf-8"))}
A, B = load("results/A.csv"), load("results/B.csv")
keys = sorted(set(A) & set(B))
def test(col):
    d = [float(B[k][col]) - float(A[k][col]) for k in keys if A[k][col] != "" and B[k][col] != ""]
    obs = sum(d) / len(d); rng = random.Random(0); hits = 0
    for _ in range(10000):
        if sum(x if rng.random() < .5 else -x for x in d) / len(d) >= obs: hits += 1
    sd = st.stdev(d)
    ma = st.mean(float(A[k][col]) for k in keys); mb = st.mean(float(B[k][col]) for k in keys)
    return ma, mb, obs, (hits + 1) / 10001, (obs / sd if sd else 0)
out = ["H0: version B is not better than version A", f"pairs: {len(keys)}"]
res = {}
for col in ("judge_score", "cosine_sim"):
    ma, mb, d, p, e = test(col); res[col] = (p, e)
    out.append(f"{col} A {ma:.2f} B {mb:.2f} diff {d:+.2f} p = {p:.3f}")
out.append(f"effect size (judge): {res['judge_score'][1]:.2f}")
j, c = res["judge_score"][0], res["cosine_sim"][0]
out.append("Conclusion: " + (f"on the judge score we reject H0 (p<0.05); " if j < .05 else "on the judge score we cannot reject H0 (p>=0.05); ")
           + ("on cosine we reject H0." if c < .05 else "on cosine the difference may be chance."))
open("results/ab.md", "w", encoding="utf-8").write("\n".join(out) + "\n"); print("\n".join(out))
