"""PageIndex-style requirement-tree ranking over a BM25 shortlist."""

import os
import re
import importlib

import llm

NAME = "llm_tree"

QUERY_SCHEMA = {
    "type": "object",
    "properties": {
        "scores": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "req": {"type": "string"},
                    "score": {"type": "integer", "minimum": 0, "maximum": 3},
                    "evidence": {"type": ["string", "null"]},
                },
                "required": ["req", "score", "evidence"],
            },
        }
    },
    "required": ["scores"],
}


def _private_bm25_rank(jd, resumes):
    def tokenize(text):
        return [
            token.rstrip(".")
            for token in re.findall(r"[a-z0-9+#.]+", text.lower())
            if token.rstrip(".")
        ]

    query = tokenize(
        jd["title"] + " " + jd["text"] + " " +
        " ".join(skill for skill in jd["must"] for _ in range(2)) + " " +
        " ".join(jd["nice"])
    )
    docs = [
        tokenize(" ".join(str(value) for value in resume.get("sections", {}).values()))
        for resume in resumes
    ]
    return [
        {"id": resume["id"], "score": sum(token in doc for token in set(query)), "why": ""}
        for resume, doc in zip(resumes, docs)
    ]


def _bm25_rank(jd, resumes):
    try:
        bm25 = importlib.import_module("rankers.bm25")
        if hasattr(bm25, "rank"):
            return bm25.rank(jd, resumes)
    except Exception:
        pass
    return sorted(
        _private_bm25_rank(jd, resumes),
        key=lambda row: (-row["score"], row["id"]),
    )


def _build_tree(resume):
    sections = resume.get("sections", {})
    lines = []
    line_ids = {}
    section_names = list(sections)
    next_id = 1

    for section in section_names:
        section_id = f"S{next_id}"
        text = str(sections[section])
        line_ids[section_id] = f"{section}: {text}"
        lines.append(f"{section_id} {section}:")

        if section.lower() == "experience":
            role_lines = [line.strip() for line in text.splitlines() if line.strip()]
            for role_index, role_line in enumerate(role_lines, start=1):
                role_id = f"{section_id}.{role_index}"
                line_ids[role_id] = role_line
                lines.append(f"  {role_id} {role_line}")
        else:
            lines.append(f"  {text}")
        next_id += 1
    return "\n".join(lines), line_ids


def rank(jd, resumes):
    k = int(os.getenv("TREE_K", "10"))
    bm25_order = _bm25_rank(jd, resumes)
    shortlist = bm25_order[:k]
    shortlist_ids = {row["id"] for row in shortlist}

    requirements = []
    for index, skill in enumerate(jd["must"], start=1):
        requirements.append((f"R{index}", skill, 2, jd["min_years"]))
    for offset, skill in enumerate(jd["nice"], start=len(requirements) + 1):
        requirements.append((f"R{offset}", skill, 1, None))

    reranked = []
    for bm25_row in shortlist:
        resume = next((item for item in resumes if item["id"] == bm25_row["id"]), None)
        if resume is None:
            continue
        tree, line_ids = _build_tree(resume)
        requirement_text = "\n".join(
            f"{req}: {skill}" + (f" (minimum {minimum} years)" if minimum is not None else "")
            for req, skill, _, minimum in requirements
        )
        prompt = (
            "Score each requirement against the resume requirement tree. "
            "Use 0=no evidence, 1=weak evidence, 2=partial evidence, "
            "3=strong complete evidence. Return one entry per requirement. "
            "Set req to the requirement id only (for example R1). "
            "Set evidence to the line id only (for example S2.1), or null if none.\n"
            f"Requirements:\n{requirement_text}\n\nResume tree:\n{tree}"
        )
        response = llm.chat_json(prompt, QUERY_SCHEMA, tag="query")

        score_by_req = {}
        evidence_by_req = {}
        for item in response.get("scores", []) if isinstance(response, dict) else []:
            if not isinstance(item, dict):
                continue
            # The model often echoes text, e.g. "R1: python (minimum 4 years)"
            # or "S2.1: built ... (S2.1)", so pull out the ids.
            req_match = re.match(r"\s*(R\d+)\b", str(item.get("req", "")))
            if not req_match:
                continue
            req = req_match.group(1)
            try:
                score = max(0, min(3, int(item.get("score", 0))))
            except (TypeError, ValueError):
                score = 0
            evidence = None
            for line_id in re.findall(r"\bS\d+(?:\.\d+)?\b", str(item.get("evidence") or "")):
                if line_id in line_ids:
                    evidence = line_id
                    break
            score_by_req[req] = score
            evidence_by_req[req] = evidence

        numerator = 0
        denominator = 0
        why_parts = []
        for req, skill, weight, _ in requirements:
            score = score_by_req.get(req, 0)
            evidence = evidence_by_req.get(req)
            numerator += weight * score
            denominator += weight * 3
            why_parts.append(f"{req} {skill}={score}" + (f"@{evidence}" if evidence else ""))
        score = numerator / denominator if denominator else 0.0
        reranked.append({
            "id": resume["id"],
            "score": float(score),
            "why": " | ".join(why_parts),
        })

    reranked.sort(key=lambda row: (-row["score"], row["id"]))

    bm25_position = {row["id"]: position for position, row in enumerate(bm25_order)}
    remaining = [
        {
            "id": row["id"],
            "score": -(bm25_position[row["id"]] + 1),
            "why": "not shortlisted",
        }
        for row in bm25_order
        if row["id"] not in shortlist_ids
    ]
    return reranked + remaining
