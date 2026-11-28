"""NRAG approach: LLM-compiled lexical resume index plus Okapi BM25."""

import re

import llm
from data.ontology import SKILLS

NAME = "nrag"

INDEX_SCHEMA = {
    "type": "object",
    "properties": {
        "skills": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {"skill": {"type": "string"}, "years": {"type": "number"}},
                "required": ["skill", "years"],
            },
        },
        "titles": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["skills", "titles"],
}


def tokenize(text):
    tokens = re.findall(r"[a-z0-9+#.]+", text.lower())
    return [token.rstrip(".") for token in tokens if token.rstrip(".")]


_ALIAS_TO_ID = {
    alias.lower(): skill_id
    for skill_id, skill in SKILLS.items()
    for alias in skill.get("aliases", [])
}


def _skill_token(name):
    """One whole token per skill so ids like rest_api are never split."""
    skill = str(name).lower().strip()
    if skill in SKILLS:
        return skill
    return _ALIAS_TO_ID.get(skill, skill)


def _resume_text(resume):
    return "\n".join(
        f"{section}: {text}"
        for section, text in resume.get("sections", {}).items()
    )


def _bm25_scores(query_tokens, docs_tokens):
    if not docs_tokens:
        return []
    lengths = [len(tokens) for tokens in docs_tokens]
    avg_length = sum(lengths) / len(lengths) if lengths else 1.0
    df = {}
    for tokens in docs_tokens:
        for token in set(tokens):
            df[token] = df.get(token, 0) + 1
    import math

    scores = []
    for tokens, length in zip(docs_tokens, lengths):
        frequencies = {}
        for token in tokens:
            frequencies[token] = frequencies.get(token, 0) + 1
        score = 0.0
        # Duplicates count: a must skill appears twice in the query, so it weighs double.
        for query_token in query_tokens:
            frequency = frequencies.get(query_token, 0)
            if not frequency:
                continue
            n = len(docs_tokens)
            idf = math.log(1 + (n - df.get(query_token, 0) + 0.5) / (df.get(query_token, 0) + 0.5))
            denominator = frequency + 1.5 * (1 - 0.75 + 0.75 * length / avg_length)
            score += idf * frequency * 2.5 / denominator
        scores.append(score)
    return scores


def rank(jd, resumes):
    skill_catalog = [
        f"{skill_id}: " + ", ".join(skill["aliases"])
        for skill_id, skill in SKILLS.items()
    ]
    docs_tokens = []
    indexes = []

    for resume in resumes:
        resume_text = _resume_text(resume)
        prompt = (
            "Extract a lexical skill index from this resume. "
            "Map used skills to a canonical skill id from the catalog when it fits, "
            "otherwise use a short lowercase name. Estimate years from role dates. "
            "Do not infer a skill that is not supported by the resume text.\n"
            f"Canonical skill catalog:\n" + "\n".join(skill_catalog) + "\n\n"
            f"Resume:\n{resume_text}"
        )
        index = llm.chat_json(prompt, INDEX_SCHEMA, tag="index")
        indexed_skills = index.get("skills", []) if isinstance(index, dict) else []
        titles = index.get("titles", []) if isinstance(index, dict) else []
        indexes.append({"skills": indexed_skills, "titles": titles})

        tokens = []
        for item in indexed_skills:
            if not isinstance(item, dict):
                continue
            skill = _skill_token(item.get("skill", ""))
            if not skill:
                continue
            try:
                years = max(0.0, float(item.get("years", 0)))
            except (TypeError, ValueError):
                years = 0.0
            tokens.extend([skill] * (min(round(years), 5) + 1))
        tokens.extend(tokenize(" ".join(str(title) for title in titles)))
        docs_tokens.append(tokens)

    # Skill ids are used as whole tokens, matching how the index stores them.
    query_tokens = []
    for skill_id in jd["must"]:
        query_tokens.extend([skill_id, skill_id])
    query_tokens.extend(jd["nice"])

    scores = _bm25_scores(query_tokens, docs_tokens)
    results = []
    for resume, score, index in zip(resumes, scores, indexes):
        matches = []
        for item in index["skills"]:
            if not isinstance(item, dict):
                continue
            skill = _skill_token(item.get("skill", ""))
            if skill in jd["must"] or skill in jd["nice"]:
                try:
                    years = float(item.get("years", 0))
                except (TypeError, ValueError):
                    years = 0.0
                matches.append(f"{skill} {years:g}y" if years else skill)
        why = ", ".join(matches[:6]) or "no indexed JD skills"
        results.append({"id": resume["id"], "score": float(score), "why": why})
    return sorted(results, key=lambda row: (-row["score"], row["id"]))
