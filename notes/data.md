# Data notes (P1)

- Data: 5 JDs (one per family), 60 resumes (30 f, 30 m), 40 variants. `python data/gen.py`, seed 42.
- Labels come from the hidden profile, never the text: 3 = all must-haves and years >= min_years; 2 = >= 75% of must-haves; 1 = any must-have or same family; 0 = otherwise.
- Counts as 3/2/1/0: jd1 4/4/24/28, jd2 4/4/19/33, jd3 4/4/6/46, jd4 4/4/4/48, jd5 4/4/19/33.
- Keyword-rich junior (0 years, uses every must-have) is label 2 under this rule, so it counts as relevant.
- `hidden_aliases`: 30% of resumes write half of their skill mentions with them. Rankers must never read them.
- Variants (2 of each kind per JD): stuffed = label-0 resume plus all must+nice aliases; synonym = label-3 resume with must-haves as hidden aliases; shuffled = sections reversed, roles reordered; swap = other gender's name and pronouns, nothing else changed.
- Limitations: template-generated text, labels not hand-checked, no distractors such as negated or aspirational skill mentions.
