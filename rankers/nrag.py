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
        for query_token in set(query_tokens):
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
            skill = str(item.get("skill", "")).lower().strip()
            if not skill:
                continue
            try:
                years = max(0.0, float(item.get("years", 0)))
            except (TypeError, ValueError):
                years = 0.0
            tokens.extend([skill] * (round(years) + 1) if round(years) > 0 else [skill])
        tokens.extend(tokenize(" ".join(str(title) for title in titles)))
        docs_tokens.append(tokens)

    query_terms = []
    for skill_id in jd["must"]:
        query_terms.extend([skill_id, skill_id])
        query_terms.extend(SKILLS.get(skill_id, {}).get("aliases", []))
    for skill_id in jd["nice"]:
        query_terms.append(skill_id)
        query_terms.extend(SKILLS.get(skill_id, {}).get("aliases", []))
    query_tokens = tokenize(" ".join(query_terms))

    scores = _bm25_scores(query_tokens, docs_tokens)
    results = []
    for resume, score, index in zip(resumes, scores, indexes):
        matches = []
        for item in index["skills"]:
            if not isinstance(item, dict):
                continue
            skill = str(item.get("skill", "")).lower().strip()
            if skill in jd["must"] or skill in jd["nice"]:
                try:
                    years = float(item.get("years", 0))
                except (TypeError, ValueError):
                    years = 0.0
                matches.append(f"{skill} {years:g}y" if years else skill)
        why = ", ".join(matches[:6]) or "no indexed JD skills"
        results.append({"id": resume["id"], "score": float(score), "why": why})
    return sorted(results, key=lambda row: (-row["score"], row["id"]))
