# P4: LLM client and rankers B and C

P4 owns every LLM call. All LLM rankers share one client: same model, temperature 0, fixed seed, JSON schema output, and a disk cache. That gives equal terms, keeps the fairness swap deterministic, and means no call is paid for twice. P4's machine also runs the final benchmark.

**Your files:** `llm.py`, `rankers/nrag.py`, `rankers/llm_tree.py`, `cache/llm/*`, `notes/llm.md`

**Before the build:** install Ollama and run `ollama pull qwen3:4b` (use `qwen3:8b` if your machine has 16 GB).

## Checklist

- [ ] 0:00–0:12 Pull the model and time one call. Post the seconds per call in team chat and pick K (10 if a call takes ≤ 8 s, else 5)
- [ ] 0:12–0:30 `llm.py` client with cache and stats
- [ ] 0:30–0:55 `rankers/nrag.py` (B)
- [ ] 0:55–1:10 `rankers/llm_tree.py` (C)
- [ ] 1:10 Final run of all rankers on this machine

## Kickoff prompt

Paste this into your coding agent after `git pull`:

```text
You are P4 on a 4-person team building a resume-ranking benchmark in ~1h45m. Read CONTRACT.md first. YOU MAY ONLY CREATE OR EDIT: llm.py, rankers/nrag.py, rankers/llm_tree.py, cache/llm/*, notes/llm.md. Do not touch any other file or requirements.txt (requests, bm25s and the stdlib are available). Never `git add .`/`-A`, never force-push or hard reset. `git pull --rebase` before every push; stage files by path.

TASK 1: llm.py, the ONLY place that calls the model.
- Config from env: OLLAMA_URL (default http://localhost:11434), OLLAMA_MODEL (default qwen3:4b).
- `chat_json(prompt: str, schema: dict, tag: str = "query") -> dict`: POST {OLLAMA_URL}/api/chat with stream=false, think=false, format=<the JSON schema>, options={"temperature": 0, "seed": 42}, timeout 180 s. Strip any <think>...</think> block before json.loads. On a parse failure retry up to 2 times, then return {} and count a json_failure.
- Disk cache: key = sha256 of model + schema + prompt; file cache/llm/<key>.json. A cache hit makes no call.
- Stats the harness reads: module globals `CURRENT_RANKER = "unknown"` and `STATS = {}`; STATS[CURRENT_RANKER] is a dict with calls, index_calls (tag == "index"), cache_hits, json_failures, seconds (wall time of real calls only).
- Add `if __name__ == "__main__":` that times one tiny call and prints the seconds. Run it and post the number to the team.

TASK 2: rankers/nrag.py, NAME = "nrag" (approach B: the LLM compiles a lexical index once, queries are pure BM25).
- Index: for each resume (already scrubbed by the harness), call chat_json(tag="index") with the resume text and the list of canonical skill ids with their "aliases" from data.ontology.SKILLS (NEVER hidden_aliases). Ask it to map every skill the person used to a canonical id when it fits, or a short lowercase name otherwise, with years estimated from the role dates. Schema: {"skills": [{"skill": string, "years": number}], "titles": [string]}. Keep the prompt identical for every resume except the resume text.
- Document tokens: each canonical skill repeated min(round(years), 5) + 1 times, plus tokenized titles. Query tokens: must skill ids twice + nice skill ids once. Score with `from rankers.bm25 import tokenize, bm25_scores` (P2 pushes these by ~0:30; until then use a temporary private copy inside nrag.py and switch to the import once it lands).
- `why`: matched canonical skills with years. Sort by (-score, id).

TASK 3: rankers/llm_tree.py, NAME = "llm_tree" (approach C: reasoning over a requirement tree, PageIndex-style).
- Shortlist: `from rankers import bm25`, take the top K of bm25.rank(jd, resumes); K = int(os.getenv("TREE_K", "10")).
- Build each resume as a tree with line ids: S1 summary, S2 experience (S2.1, S2.2 = one role per line), S3 skills, S4 education, numbered in the order the sections are given.
- Requirements R1..Rn: must skills first (with min_years), then nice. One chat_json call per shortlisted resume (tag="query") asking it to score each requirement 0-3 and cite the line id that proves it, or null. Schema: {"scores": [{"req": string, "score": integer 0-3, "evidence": string or null}]}.
- score = sum(w * s) / (3 * sum(w)) with must w = 2, nice w = 1. The shortlist is ordered by (-score, id); every other resume follows in BM25 order with score = -(its bm25 position). Return all resumes.
- `why`: e.g. "R1 python=3@S2.1 | R2 kubernetes=1@S3 | R5 kafka=0".

CHECK: `python run.py --data data/sample --rankers nrag,llm_tree`, then again: the second run must make 0 real calls (all cache hits). Write notes/llm.md (under 10 lines): the model, seconds per call, K, JSON failure count, and 2 failure cases. Commit and push the code and cache/llm/*.json (`git add cache/llm`). Time box: finished by 1:10. At 1:10 you run the final benchmark (see the integration checklist in docs/specs/README.md).
```
