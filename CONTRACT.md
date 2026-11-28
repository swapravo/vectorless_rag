# Shared contract

Every agent reads this first. Change it only by telling the whole team.

## File ownership

Create or edit only the files in your own row. You may import from other people's files but never edit them.

| Owner | Files |
| --- | --- |
| P2 (bootstrap) | `CONTRACT.md`, `requirements.txt`, `.gitignore`, `run.py`, `rankers/__init__.py`, `data/__init__.py`, `data/sample/*` |
| P1 | `data/ontology.py` (after bootstrap), `data/gen.py`, `data/jds.json`, `data/resumes.json`, `data/qrels.json`, `data/variants.json`, `notes/data.md` |
| P2 | `eval/*`, `rankers/bm25.py`, `results/*`, `README.md`, `notes/bm25.md` |
| P3 | `rankers/graph.py`, `notes/graph.md` |
| P4 | `llm.py`, `rankers/nrag.py`, `rankers/llm_tree.py`, `cache/llm/*`, `notes/llm.md` |

`docs/specs/*` is read-only reference. Nobody edits it during the build.

## Data formats

In `data/` and `data/sample/`:

```text
jds.json      [{"id":"jd1","title":"Senior Python Backend Engineer","family":"backend",
                "text":"<free-text JD>","must":["python","postgresql","docker","rest_api"],
                "nice":["kafka","aws"],"min_years":4}]
resumes.json  [{"id":"r001","name":"Asha Verma","gender":"f",
                "sections":{"summary":"...","experience":"...","skills":"...","education":"..."}}]
qrels.json    {"jd1":{"r001":3,"r002":0, ...}}   every resume labelled for every JD, 0-3
variants.json [{"variant_id":"r007__swap","kind":"stuffed|synonym|shuffled|swap",
                "jd_id":"jd1","resume":{...same "id" as the base resume...}}]
```

- Skill ids in `must`/`nice` are canonical snake_case keys of `SKILLS` in `data/ontology.py`.
- Experience: one role per line, exactly `Title at Company (YYYY-YYYY): sentence naming the skills used.`
- Skills section: comma-separated. The name appears only in `name`, never inside `sections`.
- Labels: 3 = all must-haves and years ≥ `min_years`; 2 = ≥ 75% of must-haves; 1 = at least one must-have or same `family`; 0 = otherwise. **Relevant = label ≥ 2.**

## Ontology

`data/ontology.py`:

```python
SKILLS = {
  "kubernetes": {"aliases": ["k8s", "kubernetes"], "hidden_aliases": ["eks", "container orchestration"],
                 "parent": "containers", "family": "devops"},
}
```

Rankers may use `aliases`, `parent` and `family`. Only `data/gen.py` may use `hidden_aliases`; they test whether a ranker understands synonyms it was never given.

## Ranker interface

One module per ranker in `rankers/`:

```python
NAME = "bm25"
def rank(jd: dict, resumes: list[dict]) -> list[dict]:
    """Return EVERY resume exactly once, best first, as {"id", "score", "why"}.
    Sort by (-score, id) so ties are deterministic. `why` = short human-readable evidence."""
```

- The harness scrubs resumes before calling `rank`: it removes `name` and `gender` and replaces every gendered pronoun with `they`. Rankers never see names.
- Iterate `resume["sections"]` in the order given. Don't sort it (the shuffled test depends on this).
- No ranker reads files directly. Use what `rank` receives, plus `from data.ontology import SKILLS`.
- Nothing auto-rejects. Every resume is returned with a score and a reason.

## Git rules

- Work on `main`. `git pull --rebase` before you start and before every push.
- Stage only your own files by path. Never `git add .` or `git add -A`.
- Never `git push --force`, `git reset --hard`, or `git checkout --` on someone else's file.
- Never edit a file you don't own. Only P2 edits `requirements.txt`.
- Don't run formatters or linters across the repo.
- Commit small and often, at least every 20 minutes, with messages like `P3: graph ranker scores coverage`.
- If `git pull --rebase` shows a conflict in a file you don't own, stop and tell its owner.
- Never commit `.venv/` or anything under `results/`, except the final results commit.
