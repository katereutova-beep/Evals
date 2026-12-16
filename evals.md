# evals.md — Translation loop (EN → FR → HE → EN)

## 1. Setup
- **Agents:** 3 translators (`translator-fr|he|en`, haiku, blind: each sees only the previous output) + independent judge (sonnet). Prompts in `.claude/agents/` and `versions/`.
- **Test set:** 4 English texts (psychology), 81–84 words: t1 abstract, t2 news, t3 idioms, t4 facts (names, numbers, date, negations). Fictitious names only.
- **Noise grid:** none, char 20%, char 40%, word 20%, word 40%; seed 42; noise applied before translator-fr only. 4 texts × 5 = 20 loops per version.
- **Version A:** one-line prompt. **Version B:** role + task (silently list names/numbers/dates/negations, check they survived) + output-only format.

## 2. Results
| noise | cosine A | judge A (/5) | cosine B | judge B (/5) |
|---|---|---|---|---|
| none | 0.66 | 2.25 | 0.96 | 3.75 |
| char 20% | 0.92 | 3.00 | 0.89 | 2.75 |
| char 40% | 0.86 | 1.75 | 0.84 | 1.75 |
| word 20% | 0.55 | 1.00 | 0.56 | 1.00 |
| word 40% | 0.10 | 1.00 | 0.21 | 1.00 |

Files: [A.csv](results/A.csv), [B.csv](results/B.csv), [noise-A.png](results/noise-A.png), [confusion.md](results/confusion.md) / [confusion.png](results/confusion.png), [ab.md](results/ab.md), [human.csv](results/human.csv). Full intermediate texts: `runs/log-A.jsonl`, `runs/log-B.jsonl`.

- **Noise:** random-word noise hurts far more than typos. Typos barely move cosine (0.9 → 0.86); word noise collapses it.
- **A/B (20 pairs, paired permutation, one-sided):** judge A 1.80 → B 2.05, p = 0.222; cosine 0.62 → 0.69, p = 0.112. H0 "B is not better" is **not rejected**; the gain may be chance.
- **Judge vs humans (10 labelled rows):** judge agent acc 0.60 (TP 0, FP 1, FN 3, TN 6); cosine ≥ 0.85 acc 0.80 (TP 3, FP 2, FN 0, TN 5). Tiny sample.

## 3. When does each metric lie?
- **Cosine:** high when names change (t4: "Ron" → "Ruach", cos 0.95, human: broken) — it misses small but meaningful edits, and it only works when output is real text.
- **Levenshtein:** low for good paraphrases (different wording, same meaning); not a meaning metric.
- **Judge agent:** very strict (scored "meaning kept" only once of 10 in the labelled rows), so it under-credits outputs humans accepted as fine.
- **Human labels:** I first marked two rows "kept" whose final text was an API error message; corrected to "no". Humans can mislabel too.

## 4. 10/90 audit (from the CSVs; per version)
| | calls | tokens in | tokens out | cost |
|---|---|---|---|---|
| A | 80 | 120k | 41k | $0.21 |
| B | 80 | 123k | 47k | $0.22 |

Per loop: 3 haiku calls (product) + 1 sonnet call (testing). The CSV does not split cost by call type, so the exact product/testing share is not measured here. Everything in this exercise is testing (judge, version B, reruns, smoke tests); the "product" is only the single A loop. Cost of the final runs: $0.43; including the earlier smoke run ($0.51) and one interrupted run (not measured), at least $0.94.

## 5. Limits
- Only 4 texts, 10 human labels, 1 repeat (one seed).
- 3 of 20 loops in A ended in a haiku **API safety error** (`[bio]` classifier) on 40% word-noise texts, 0 in B. These count as failures (judge score 1) rather than being removed.
- In A the translator-he step also broke on t3 (idioms) and t2 even without noise, so the "none" row for A is dragged down by two failures.
- Judge and translators are LLMs; a single judge run per loop.

## 6. Next steps (homework)
- More texts and repeats (3 seeds), confidence intervals.
- Tune the cosine threshold against human labels; add a second human rater and agreement.
- Check why haiku refuses some noisy texts; retry or fall back to another model.
