# Resume Ranking Benchmark: team specs

A benchmark of four vectorless rankers on synthetic resumes, built in under 2 hours. Each person owns separate files, so all four can push to `main` without merge conflicts.

Read [CONTRACT.md](../../CONTRACT.md) first, then your own spec.

| Person | Spec | Builds |
| --- | --- | --- |
| P1 | [P1-data.md](P1-data.md) | Data and ground truth |
| P2 | [P2-harness-bm25.md](P2-harness-bm25.md) | Evaluation harness, BM25, final README |
| P3 | [P3-graph.md](P3-graph.md) | Skill knowledge graph ranker |
| P4 | [P4-llm.md](P4-llm.md) | LLM client, rankers B and C, final run |

| Approach | Family | LLM calls | Owner |
| --- | --- | --- | --- |
| A. BM25 (section-weighted) | Lexical baseline | 0 | P2 |
| B. LLM-compiled index (NRAG-style) | LLM rewrites each resume once, then pure BM25 | 1 per resume, once | P4 |
| C. Requirement tree reasoning (PageIndex-style) | LLM scores each requirement against the resume's section tree, top 10 from A only | 10 per JD | P4 |
| D. Skill knowledge graph | NetworkX graph + skill ontology, no embeddings | 0 | P3 |

## Setup

The bootstrap (skeleton, starter ontology, sample data, `run.py`) is already in the repo. Install Python 3.10+, then:

```bash
git clone <repo-url> && cd <repo>
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run.py --data data/sample --rankers all      # should run without crashing
```

Until rankers exist, each one is skipped with a warning. That is expected.

P4 also installs Ollama and runs `ollama pull qwen3:4b` (use `qwen3:8b` on a 16 GB machine).

## Phases (minutes from kickoff)

1. **0:00–0:12 Setup.** Clone, make a virtual environment, read the contract. P4 pulls the model and times one call.
2. **0:12–0:50 Build.** Everyone builds against `data/sample/`. P1 pushes the expanded ontology by 0:25 and the full data by 0:45.
3. **0:50–1:10 Integrate.** Switch to `data/`, fix what breaks, P2 runs the non-LLM rankers end to end.
4. **1:10 Code freeze.** Final run of everything on P4's machine (it has Ollama), so latency is measured on one machine.
5. **1:30–1:50 Write-up.** P2 writes the README from `results/report.md` and everyone's `notes/` file. Submit with 10 minutes spare.

**Tell your agent the time.** Each prompt has a time box. If your agent is past it, stop it, commit what works, and tell the team.

## Integration and submission

Code freezes at **1:10**. After that only P4 runs the benchmark and only P2 edits the README. Anything still broken gets cut and named in the limitations, not fixed.

- [ ] 1:10 Everyone has pushed; `git log --oneline -15` shows all four people's commits
- [ ] 1:12 P4: `git pull --rebase`, then `python run.py --data data --rankers all --out results`. If it is still running at 1:35, rerun with `TREE_K=5`
- [ ] 1:30 P4: `git add -f results/report.md results/results.json`, commit "final results", push. P4 owns `results/` for this one commit
- [ ] 1:30 P1, P3 and P4 push their `notes/*.md` with two failure cases each
- [ ] 1:35 P2 writes `README.md`: problem, the 4 approaches and their families, data and label rule, the main table copied from `results/report.md`, robustness and fairness table, cost per JD, failure cases from `notes/`, limitations, how to run
- [ ] 1:50 Everyone reads the README once and checks the fairness swap row says PASS for every ranker
- [ ] 1:55 Submit

**Limitations to name in the README:** template-generated data with labels not hand-checked; 5 JDs, so differences under about 0.05 nDCG are noise; C reranks only BM25's top K, so it inherits BM25's recall; JDs are given as structured fields, which stands in for one shared JD-parsing call; latency was measured on one laptop.

**If time runs short, cut in this order:** C's K from 10 to 5 → robustness on 1 variant per kind → drop C entirely and report three approaches (A, B, D are still three different families).
