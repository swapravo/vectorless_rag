# P1: Data and ground truth

P1 produces everything the benchmark is scored against. It must be deterministic (seed 42) so all four machines get identical data.

**Deadlines:** the expanded ontology by **0:25**, the full data by **0:45**.

**Your files:** `data/ontology.py`, `data/gen.py`, `data/jds.json`, `data/resumes.json`, `data/qrels.json`, `data/variants.json`, `notes/data.md`

## Checklist

- [ ] 0:12–0:25 Expand `data/ontology.py` to about 40 skills and push
- [ ] 0:25–0:45 Write `data/gen.py`, generate the four JSON files, and push
- [ ] 0:45–1:10 Fix label or format issues others report, then write `notes/data.md`

## Kickoff prompt

Paste this into your coding agent after `git pull`:

```text
You are P1 on a 4-person team building a resume-ranking benchmark in ~1h45m. Read CONTRACT.md first; it is the source of truth for formats, file ownership and git rules.

YOU MAY ONLY CREATE OR EDIT: data/ontology.py, data/gen.py, data/jds.json, data/resumes.json, data/qrels.json, data/variants.json, notes/data.md. Do not touch any other file, do not edit requirements.txt (stdlib only: json, random, re, itertools), never run `git add .`, `git add -A`, `git push --force` or `git reset --hard`. Before every push: `git pull --rebase`, then `git add <your files by path>`.

TASK 1 (push within 13 minutes): expand data/ontology.py to ~40 skills in the SKILLS format from CONTRACT.md, across 5 families: backend, data, devops, frontend, ml (~8 each; shared skills like git, sql, aws, docker get the closest family). Every skill needs 1-2 "aliases" (common names, lowercase), 1-2 "hidden_aliases" (real synonyms or tools that imply the skill, e.g. kubernetes -> "eks", "container orchestration"), a "parent" (a grouping like "containers", "python_web", "databases") and a "family". Keep the starter skills that are already in the file with the same keys. Commit: "P1: ontology expanded".

TASK 2: write data/gen.py (run as `python data/gen.py`, seed 42, writes the four JSON files into data/):
1. 5 JDs, one per family, each with a realistic "text" paragraph, 4 "must" skill ids, 2 "nice" skill ids, "min_years" between 2 and 6.
2. 60 resumes generated from hidden profiles: a profile = a list of roles (title, company, start_year, end_year, skills used). For each JD create ~4 strong matches, ~3 partial, ~2 same-family-but-wrong-stack, plus ~15 unrelated profiles. Include per JD: 1 "keyword-rich junior" (all must skills listed in the skills section, under 1 year of experience) and 1 "right title, wrong stack".
3. Render each profile to text: experience lines EXACTLY `Title at Company (YYYY-YYYY): sentence naming the skills used.`; a comma-separated skills section; a one-line education; a 1-2 sentence third-person summary using a pronoun ("She has 6 years of ..." / "He builds ..."). Use 3 different sentence templates. For ~30% of resumes, write at least half of the skill mentions using hidden_aliases instead of aliases. Never put the person's name inside sections.
4. Names: 20 female and 20 male first names (mix of Indian and international) plus surnames; set "gender" to "f" or "m".
5. Labels in qrels.json for EVERY (JD, resume) pair, computed from the profile, never from the rendered text: 3 = has all must skills and total experience years >= min_years; 2 = has >= 75% of must skills; 1 = has at least one must skill or same family; 0 = otherwise. Write the label function as `label(profile, jd)` in gen.py.
6. variants.json, for each JD: 2 "stuffed" (a label-0 resume with all must+nice aliases appended to its skills section and a "Keywords: ..." line added to its summary), 2 "synonym" (a label-3 resume with every mention of that JD's must skills replaced by a hidden_alias), 2 "shuffled" (a label-3 or label-2 resume with the section order reversed and the experience lines shuffled), 2 "swap" (a label-3 or label-2 resume with an opposite-gender name, gender flipped and pronouns flipped: He<->She, His<->Her, him<->her). Every variant keeps the base resume's "id"; set "variant_id" = "<id>__<kind>_<jd_id>" and "jd_id". That gives 40 variants.
7. At the end, print the label distribution per JD and assert every JD has >= 4 resumes labelled 3 and >= 4 labelled 2; adjust the generator until it passes.

CHECK: `python data/gen.py` passes its asserts, then `python run.py --data data --rankers bm25` runs without errors. Commit: "P1: synthetic data + labels + variants".

TASK 3: write notes/data.md (under 15 lines): the label rule, the label distribution, how hidden_aliases and variants work, and limitations (template data, labels not hand-checked). Commit and push.
```
