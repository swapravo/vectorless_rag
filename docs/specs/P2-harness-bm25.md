# P2: Harness, BM25 and README

P2 owns how every ranker is scored, so the comparison is on equal terms by construction.

**Your files:** `eval/*`, `rankers/bm25.py`, `run.py`, `results/*`, `notes/bm25.md`, `README.md`

The bootstrap is already in the repo, so start with the prompt below. Do not run a bootstrap prompt again.

## Checklist

- [x] Bootstrap pushed
- [ ] 0:12–0:30 BM25 ranker, with `tokenize` and `bm25_scores` exposed for P4
- [ ] 0:30–1:10 Full harness: scrubbing, metrics, robustness, fairness, cost, report
- [ ] 1:30–1:50 README from `results/report.md` and `notes/*`

## Kickoff prompt

Paste this into your coding agent after `git pull`:

```text
You are P2 on a 4-person team building a resume-ranking benchmark. Read CONTRACT.md first. YOU MAY ONLY CREATE OR EDIT: eval/*, rankers/bm25.py, run.py, notes/bm25.md, and later README.md. Never touch other people's files, never `git add .`/`-A`, never force-push. `git pull --rebase` before every push; stage files by path.

TASK 1 (push within 18 minutes): rankers/bm25.py, NAME = "bm25". Expose two helpers other rankers will import, so keep their signatures stable: `tokenize(text) -> list[str]` (lowercase, regex [a-z0-9+#.]+, strip trailing dots) and `bm25_scores(query_tokens, docs_tokens) -> list[float]` (bm25s; if its API fights you for more than 10 minutes, implement Okapi BM25 yourself with k1=1.5, b=0.75). Document tokens = all sections in the given order, with the skills section counted twice. Query = JD title + text + each must skill and its `aliases` from data.ontology.SKILLS twice + nice skills once. Never use hidden_aliases. `why` = up to 6 query terms found in the resume. Sort by (-score, id). Commit "P2: bm25 ranker".

TASK 2: the evaluation harness, called from run.py as `eval.harness.run_all(data_dir, ranker_names, out_dir, skip_robustness)`:
- eval/scrub.py: `scrub(resume)` returns a deep copy without "name" and "gender", with every whole-word, case-insensitive he/she/him/her/his/hers/himself/herself/mr/mrs/ms replaced by "they". Rankers only ever see scrubbed resumes.
- eval/metrics.py: nDCG@10 (gain 2^rel - 1, log2 discount, ideal ranking from qrels for that JD), Precision@5 and MRR with relevant = label >= 2.
- eval/harness.py: for each ranker and JD, time `rank()` with time.perf_counter, check it returns every id exactly once (log an error if not), and compute the metrics. Cost: before each ranker set `llm.CURRENT_RANKER = name` if `import llm` works; afterwards read `llm.STATS[name]`, a dict with calls, index_calls, cache_hits, json_failures, seconds; treat it as zeros if llm is missing.
- Robustness: for each variant, rank the pool with the base resume replaced by the variant (same id) for the variant's jd_id, and compare the rank to the base rank from the main run (1-based). Summaries per ranker: stuffed = mean rank gain and share of stuffed variants in the top 10; synonym = mean rank drop; shuffled = mean |rank change|; swap = max |rank change| with PASS only if it is exactly 0.
- eval/report.py writes results/results.json and results/report.md with: a main table (ranker | nDCG@10 | P@5 | MRR | sec/JD | LLM calls/JD | index LLM calls | JSON failures), a robustness table, a per-JD nDCG table, and the top 5 with `why` for jd1 for each ranker.

CHECK: `python run.py --data data/sample --rankers bm25` and then `--rankers all` produce results/report.md. Write notes/bm25.md (under 8 lines: approach plus 2 failure cases you see in the report). Commit "P2: harness".
```
