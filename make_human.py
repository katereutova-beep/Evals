"""Blind labelling sheet: 10 rows of A.csv (seed 1, >=4 from 40% noise), no scores. Fill human_kept with yes/no."""
import csv, json, random
rows = list(csv.DictReader(open("results/A.csv", encoding="utf-8")))
log = {(d["text"], d["noise"], str(d["level"])): d for d in map(json.loads, open("runs/log-A.jsonl", encoding="utf-8"))}
ids = list(range(len(rows)))
rng = random.Random(1)
hard = [i for i in ids if float(rows[i]["level"]) == 0.4]
pick = rng.sample(hard, 4)
pick += rng.sample([i for i in ids if i not in pick], 6)
rng.shuffle(pick)
with open("results/human.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(["id", "original", "final", "human_kept"])
    for i in pick:
        r = rows[i]; d = log[(r["text"], r["noise"], str(float(r["level"])))]
        w.writerow([i, d["original"], d["final"], ""])
print("wrote results/human.csv - fill human_kept with yes/no (meaning kept?)")
