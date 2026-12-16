# Evals — translation loop (EN → FR → HE → EN)

Class exercise (Part B): a translation circle of three blind translator agents, a noise generator,
a semantic measuring tool and an independent judge agent. Findings: see [evals.md](evals.md).

## Structure
| Path | What |
|---|---|
| `.claude/agents/` | translator-fr / -he / -en (haiku), judge (sonnet) |
| `versions/A`, `versions/B` | prompt versions (B = changed prompt for the A/B test) |
| `texts/t1..t4.txt` | test set |
| `noise.py`, `judge_tools.py`, `run_loop.py` | noise, Levenshtein + cosine, the loop |
| `plot.py`, `make_human.py`, `confusion.py`, `ab_test.py` | graph, blind labelling sheet, confusion matrices, permutation test |
| `runs/` | `log-A.jsonl`, `log-B.jsonl` (every intermediate text) |
| `results/` | `A.csv`, `B.csv`, `human.csv`, `noise-A.png`, `confusion.*`, `ab.md` |

Run: `uv run run_loop.py --version A` (then `B`), `uv run plot.py`, `uv run confusion.py`, `uv run ab_test.py`.

## Screenshots
**Quality vs noise (version A)**
![noise](results/noise-A.png)

**Judge vs cosine against human labels**
![confusion](results/confusion.png)

**Runs**
![run A](screenshots/run-A.png)
![run B](screenshots/run-B.png)

## Results in one line
Word noise hurts much more than typos; version B is slightly better than A but not significantly
(judge p = 0.222, cosine p = 0.112); cosine ≥ 0.85 agrees with the human labels more (0.80) than the judge agent (0.60), on only 10 labels.
