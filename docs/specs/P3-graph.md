# P3: Skill knowledge graph ranker

P3 builds the graph approach: a NetworkX graph over the skill ontology, with no embeddings and no LLM calls. It should be the most robust and the easiest to explain. Start on the 8 starter skills and pick up the full ontology when P1 pushes it at 0:25.

**Your files:** `rankers/graph.py`, `notes/graph.md`

## Checklist

- [ ] 0:12–0:40 Extract skills and years, build the graph, score coverage
- [ ] 0:40–1:10 Run on the real data, tune weights once, write `notes/graph.md`

## Kickoff prompt

Paste this into your coding agent after `git pull`:

```text
You are P3 on a 4-person team building a resume-ranking benchmark in ~1h45m. Read CONTRACT.md first. YOU MAY ONLY CREATE OR EDIT: rankers/graph.py and notes/graph.md. Do not touch any other file or requirements.txt (networkx, re and the stdlib are available). Never `git add .`/`-A`, never force-push or hard reset. `git pull --rebase` before every push; stage your files by path.

Build rankers/graph.py with NAME = "graph" and rank(jd, resumes) per CONTRACT.md. No LLM and no embeddings: this is the vectorless graph approach.

1. Skill extraction: `from data.ontology import SKILLS`. For each skill, match the skill id (underscores as spaces) and its "aliases" case-insensitively with boundaries (?<![a-z0-9]) and (?![a-z0-9]). NEVER use "hidden_aliases"; they are held out to test synonym robustness.
2. Years per skill: parse each experience line `Title at Company (YYYY-YYYY): ...`. Every skill mentioned in that line gets (end - start) years, summed across lines. A skill found only in the summary or skills section gets 0.5 years. Total experience = sum of role durations. Mentioning a skill more than once in a line adds nothing (this is the keyword-stuffing defence).
3. Graph (networkx.DiGraph): nodes `cand:<id>`, `skill:<id>`, `group:<parent>`, `family:<family>`; edges cand->skill (weight = years), skill->group, group->family.
4. Score for a JD: for each required skill s (must weight 2, nice weight 1): match = 1.0 if the candidate has s; 0.5 if the candidate has another skill under the same group (path through group:<parent>); 0.25 if only the same family; else 0. For must skills with an exact match, multiply by (0.5 + 0.5 * min(1, years_s / jd["min_years"])). score = sum(w * match) / sum(w), plus 0.05 if total experience >= min_years. Sort by (-score, id).
5. `why`: compact evidence per requirement, e.g. "python 5y | kubernetes~docker (containers) | kafka missing | 6y total".
6. Build the graph once per call to rank(); it must be deterministic (no randomness, no set-ordering effects in output).

CHECK: `python run.py --data data/sample --rankers graph` runs and the top results look sensible. When P1 pushes data/ (around 0:45), `git pull --rebase` and run `python run.py --data data --rankers graph,bm25`. Tune the 0.5/0.25 weights at most once, and only on jd1, to avoid overfitting.

Write notes/graph.md (under 8 lines): the approach, why it is vectorless, and 2 failure cases from results/report.md. Commit "P3: graph ranker" and push. Time box: finished by 1:10.
```
