# /// script
# dependencies = ["sentence-transformers", "rapidfuzz"]
# ///
"""Blind translation loop EN->FR->HE->EN over every text x noise condition, judged by a fresh sonnet agent.
Usage: uv run run_loop.py --version A|B [--workers 4] [--texts t1,t2]
Every step is a fresh `claude -p` call (no shared context). Intermediate texts go to runs/log-<V>.jsonl."""
import argparse, csv, json, re, shutil, subprocess, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import judge_tools
from noise import char_noise, word_noise

ROOT = Path(__file__).parent
SEED = 42
CONDITIONS = [("none", 0.0), ("char", 0.2), ("char", 0.4), ("word", 0.2), ("word", 0.4)]
CLAUDE = shutil.which("claude") or "claude"
lock, enc_lock = threading.Lock(), threading.Lock()
totals = {"in": 0, "out": 0, "cost": 0.0, "calls": 0}


def call(model, system, stdin):
    for attempt in range(3):
        r = subprocess.run([CLAUDE, "-p", "--model", model, "--system-prompt", system,
                            "--output-format", "json", "--no-session-persistence",
                            "--tools", "", "--disable-slash-commands"],
                           input=stdin, capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
        if r.returncode == 0 and r.stdout.strip():
            break
        try:                                            # a model refusal is a result, not a crash
            if json.loads(r.stdout).get("stop_reason") == "refusal":
                break
        except Exception:
            pass
        time.sleep(3 * (attempt + 1))
    else:
        raise RuntimeError(f"claude failed (rc={r.returncode}): {r.stderr[:300]} | {r.stdout[:300]}")
    d = json.loads(r.stdout)
    if d.get("stop_reason") == "refusal" and not d.get("result"):
        d["result"] = "[MODEL REFUSED TO TRANSLATE]"
    u = d.get("usage", {})
    tin = u.get("input_tokens", 0) + u.get("cache_creation_input_tokens", 0) + u.get("cache_read_input_tokens", 0)
    with lock:
        totals["in"] += tin; totals["out"] += u.get("output_tokens", 0)
        totals["cost"] += d.get("total_cost_usd", 0); totals["calls"] += 1
    return d["result"].strip(), tin, u.get("output_tokens", 0), d.get("total_cost_usd", 0)


def parse_json(s):
    m = re.search(r"\{.*\}", s, re.S)
    return json.loads(m.group(0)) if m else {}


def run_one(ver, tname, original, kind, level, prompts, judge_prompt, log, n, total):
    noisy = original if kind == "none" else (char_noise if kind == "char" else word_noise)(original, level, SEED)
    texts, tin, tout, cost, t0 = [noisy], 0, 0, 0.0, time.time()
    for step in ("fr", "he", "en"):                      # each step sees ONLY the previous output
        out, a, b, c = call("haiku", prompts[step], texts[-1])
        texts.append(out); tin += a; tout += b; cost += c
    final = texts[-1]
    with enc_lock:
        m = judge_tools.metrics(original, final)
    jin = json.dumps({"ORIGINAL": original, "FINAL": final, "metrics": m}, ensure_ascii=False)
    jtxt, a, b, c = call("sonnet", judge_prompt, jin)
    tin += a; tout += b; cost += c
    try:
        j = parse_json(jtxt)
    except Exception:
        j = {}
    score = j.get("score", "")
    row = {"text": tname, "noise": kind, "level": level, "cosine_sim": m["cosine_sim"],
           "levenshtein_sim": m["levenshtein_sim"], "judge_score": score,
           "meaning_preserved": j.get("meaning_preserved", ""), "input_tokens": tin,
           "output_tokens": tout, "cost_usd": round(cost, 5), "seconds": round(time.time() - t0, 1)}
    with lock:
        log.write(json.dumps({**row, "original": original, "noisy": noisy, "french": texts[1],
                              "hebrew": texts[2], "final": final, "judge": j or jtxt},
                             ensure_ascii=False) + "\n"); log.flush()
        print(f"[{n}/{total}] {tname} {kind} {level} cos {m['cosine_sim']:.2f} judge {score} "
              f"{'OK' if j.get('meaning_preserved') else 'FAIL'}", flush=True)
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", required=True, choices=["A", "B"])
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--texts", default="")
    a = ap.parse_args()
    body = lambda p: p.read_text(encoding="utf-8").strip()
    prompts = {s: body(ROOT / "versions" / a.version / f"translator-{s}.md") for s in ("fr", "he", "en")}
    judge_prompt = body(ROOT / "versions" / "judge.md")
    files = sorted((ROOT / "texts").glob("t*.txt"))
    if a.texts:
        files = [f for f in files if f.stem in a.texts.split(",")]
    jobs = [(f.stem, f.read_text(encoding="utf-8").strip(), k, l) for f in files for k, l in CONDITIONS]
    (ROOT / "runs").mkdir(exist_ok=True); (ROOT / "results").mkdir(exist_ok=True)
    t0, rows = time.time(), []
    with open(ROOT / "runs" / f"log-{a.version}.jsonl", "w", encoding="utf-8") as log, \
            ThreadPoolExecutor(a.workers) as ex:
        futs = [ex.submit(run_one, a.version, t, o, k, l, prompts, judge_prompt, log, i + 1, len(jobs))
                for i, (t, o, k, l) in enumerate(jobs)]
        rows = [f.result() for f in futs]
    out = ROOT / "results" / f"{a.version}.csv"
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    s = int(time.time() - t0)
    print(f"saved {out.name} - runs/log-{a.version}.jsonl\n{totals['calls']} calls - {totals['in']//1000}k tokens in - "
          f"{totals['out']/1000:.1f}k out - ${totals['cost']:.2f} - {s//60}m{s%60:02d}s")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
