"""Generate the benchmark data: python data/gen.py (deterministic, seed 42)."""
import itertools
import json
import random
import re
from pathlib import Path

from ontology import SKILLS

SEED = 42
NOW = 2026
OUT = Path(__file__).resolve().parent

JDS = [
    {"id": "jd1", "title": "Senior Backend Engineer", "family": "backend",
     "text": "We are hiring a senior engineer to design and run the services behind our payments product. "
             "You will write Python, model data in PostgreSQL, expose a clean REST API and ship with Docker. "
             "Exposure to Kafka and AWS helps.",
     "must": ["python", "postgresql", "docker", "rest_api"], "nice": ["kafka", "aws"], "min_years": 4},
    {"id": "jd2", "title": "Data Engineer", "family": "data",
     "text": "Join the data platform team to build reliable batch pipelines. Daily work is Spark and Python jobs, "
             "heavy SQL, and orchestration in Airflow. Snowflake or Kafka experience is a bonus.",
     "must": ["spark", "sql", "airflow", "python"], "nice": ["snowflake", "kafka"], "min_years": 3},
    {"id": "jd3", "title": "DevOps Engineer", "family": "devops",
     "text": "We need someone to own our cloud platform: Kubernetes clusters on AWS, provisioned with Terraform, "
             "with CI/CD for every service. Prometheus monitoring and Linux depth are welcome.",
     "must": ["kubernetes", "terraform", "aws", "ci_cd"], "nice": ["prometheus", "linux"], "min_years": 5},
    {"id": "jd4", "title": "Frontend Engineer", "family": "frontend",
     "text": "Build the web app our customers use every day. You are fluent in React, TypeScript, JavaScript and CSS "
             "and care about performance. Redux and Webpack knowledge is a plus.",
     "must": ["react", "typescript", "javascript", "css"], "nice": ["redux", "webpack"], "min_years": 3},
    {"id": "jd5", "title": "Machine Learning Engineer", "family": "ml",
     "text": "Ship language understanding models to production. You will use Python, PyTorch and scikit-learn "
             "on NLP problems. MLOps and Docker experience are nice to have.",
     "must": ["python", "pytorch", "nlp", "scikit_learn"], "nice": ["mlops", "docker"], "min_years": 2},
]

TITLES = {
    "backend": ["Backend Engineer", "Software Engineer", "API Developer"],
    "data": ["Data Engineer", "Analytics Engineer", "Data Developer"],
    "devops": ["DevOps Engineer", "Platform Engineer", "Site Reliability Engineer"],
    "frontend": ["Frontend Engineer", "UI Developer", "Web Developer"],
    "ml": ["Machine Learning Engineer", "Applied Scientist", "AI Engineer"],
}
FIELDS = {"backend": "backend development", "data": "data engineering", "devops": "infrastructure work",
          "frontend": "frontend development", "ml": "machine learning"}
COMPANIES = ["Finlytics", "Cartwheel", "Brightloop", "Pixelworks", "Nimbus", "Mapleleaf", "Streamline",
             "Cloudharbor", "Webnest", "Quantora", "Bluepeak", "Lumenly", "Northwind", "Kitefin", "Orbital"]
EXPERIENCE = [
    "Built and maintained production systems using {}.",
    "Delivered several team projects with {}.",
    "Owned day-to-day engineering work involving {}.",
]
SUMMARIES = [
    "{He} has {years} of experience in {field}.",
    "{He} builds dependable systems and brings {years} of experience in {field}.",
    "With {years} in {field}, {he} takes pride in {his} work.",
]
DEGREES = ["B.Tech in Computer Science", "B.Sc in Software Engineering", "M.Sc in Computer Science",
           "B.E in Information Technology", "BCA", "M.Tech in Electronics"]
FEMALE = ["Asha", "Meera", "Priya", "Ananya", "Kavya", "Divya", "Neha", "Isha", "Lakshmi", "Sara",
          "Emma", "Sofia", "Chloe", "Amara", "Yuki", "Elena", "Fatima", "Grace", "Hana", "Lucia"]
MALE = ["Rohan", "Arjun", "Vikram", "Karthik", "Rahul", "Aditya", "Nikhil", "Sanjay", "Imran", "Daniel",
        "Lucas", "Kenji", "Mateo", "Noah", "Omar", "Liam", "Chidi", "Viktor", "Andre", "Samuel"]
SURNAMES = ["Verma", "Iyer", "Nair", "Das", "Menon", "Sharma", "Reddy", "Okafor", "Martin", "Sato",
            "Haddad", "Garcia", "Novak", "Kim", "Silva", "Brown", "Khan", "Rossi", "Larsen", "Mehta"]


def pool(family, exclude=()):
    return [s for s, v in SKILLS.items() if v["family"] == family and s not in exclude]


def career(rng, title, skills, years):
    """Split `years` and `skills` over one or two roles, oldest first."""
    n_roles = 2 if years >= 2 and len(skills) >= 2 else 1
    first = rng.randint(1, years - 1) if n_roles == 2 else years
    spans = [first, years - first][:n_roles]
    skills = rng.sample(skills, len(skills))
    start = NOW - years
    roles = []
    for i, span in enumerate(spans):
        used = skills[i::n_roles]
        roles.append({"title": title, "company": rng.choice(COMPANIES), "start_year": start,
                      "end_year": start + span, "skills": used})
        start += span
    return roles


def make_profiles(rng):
    profiles = []

    def add(family, kind, title, skills, years):
        profiles.append({"family": family, "kind": kind, "roles": career(rng, title, skills, years)})

    for jd in JDS:
        family, must, low = jd["family"], jd["must"], jd["min_years"]
        wrong = pool(family, exclude=must)
        for _ in range(4):
            add(family, "strong", rng.choice([jd["title"], *TITLES[family]]),
                must + rng.sample(jd["nice"], rng.randint(0, 2)), rng.randint(low, low + 5))
        for missing in rng.sample(must, 3):
            add(family, "partial", rng.choice(TITLES[family]),
                [s for s in must if s != missing] + rng.sample(jd["nice"], rng.randint(0, 1)),
                rng.randint(2, low + 3))
        add(family, "wrong_stack", rng.choice(TITLES[family]), rng.sample(wrong, 4), rng.randint(2, 8))
        add(family, "right_title_wrong_stack", jd["title"], rng.sample(wrong, 4), rng.randint(low, low + 4))
        add(family, "junior", "Junior " + TITLES[family][0], list(must), 0)

    for family in TITLES:
        musts = {s for jd in JDS if jd["family"] == family for s in jd["must"]}
        for _ in range(2):
            add(family, "unrelated", rng.choice(TITLES[family]),
                rng.sample(pool(family, exclude=musts), 3), rng.randint(1, 9))

    rng.shuffle(profiles)  # ids must not reveal the kind: rankers break ties by id
    return profiles


def assign_identity(rng, profiles):
    female, male = rng.sample(FEMALE, len(FEMALE)), rng.sample(MALE, len(MALE))
    genders = ["f", "m"] * (len(profiles) // 2)
    rng.shuffle(genders)
    names = set()
    cycles = {"f": itertools.cycle(female), "m": itertools.cycle(male)}
    hidden = set(rng.sample([i for i, p in enumerate(profiles) if p["kind"] != "junior"],
                            round(0.3 * len(profiles))))
    for i, (profile, gender) in enumerate(zip(profiles, genders)):
        first = next(cycles[gender])
        name = f"{first} {rng.choice(SURNAMES)}"
        while name in names:
            name = f"{first} {rng.choice(SURNAMES)}"
        names.add(name)
        profile.update(id=f"r{i + 1:03d}", name=name, gender=gender, uses_hidden=i in hidden)


def total_years(profile):
    return sum(r["end_year"] - r["start_year"] for r in profile["roles"])


def profile_skills(profile):
    return list(dict.fromkeys(s for r in profile["roles"] for s in r["skills"]))


def label(profile, jd):
    have = set(profile_skills(profile))
    matched = len(have & set(jd["must"]))
    if matched == len(jd["must"]) and total_years(profile) >= jd["min_years"]:
        return 3
    if matched >= 0.75 * len(jd["must"]):
        return 2
    if matched or profile["family"] == jd["family"]:
        return 1
    return 0


def render(profile):
    """Profile -> resume. Seeded per id, so a changed name or gender alters only name and pronouns."""
    rng = random.Random(f"{SEED}:{profile['id']}")
    mentions = [s for r in profile["roles"] for s in r["skills"]] + profile_skills(profile)
    hidden = set()
    if profile["uses_hidden"]:
        hidden = set(rng.sample(range(len(mentions)), (len(mentions) + 1) // 2))
    terms = iter([rng.choice(SKILLS[s]["hidden_aliases" if i in hidden else "aliases"])
                  for i, s in enumerate(mentions)])

    experience = []
    for role in profile["roles"]:
        used = ", ".join(next(terms) for _ in role["skills"])
        experience.append(f"{role['title']} at {role['company']} ({role['start_year']}-{role['end_year']}): "
                          + rng.choice(EXPERIENCE).format(used))
    skills = ", ".join(terms)

    she = profile["gender"] == "f"
    years = total_years(profile)
    summary = rng.choice(SUMMARIES).format(
        He="She" if she else "He", he="she" if she else "he", his="her" if she else "his",
        years="under 1 year" if years == 0 else f"{years} year{'s' if years > 1 else ''}",
        field=FIELDS[profile["family"]])
    education = f"{rng.choice(DEGREES)}, {profile['roles'][0]['start_year']}"
    return {"id": profile["id"], "name": profile["name"], "gender": profile["gender"],
            "sections": {"summary": summary, "experience": "\n".join(experience),
                         "skills": skills, "education": education}}


def term_pattern(terms):
    body = "|".join(re.escape(t) for t in sorted(terms, key=len, reverse=True))
    return re.compile(rf"(?<![a-z0-9])(?:{body})(?![a-z0-9])", re.IGNORECASE)


def visible_terms(skill):
    return SKILLS[skill]["aliases"] + [skill.replace("_", " ")]


def stuffed(rng, profile, resume, jd):
    words = ", ".join(a for s in jd["must"] + jd["nice"] for a in SKILLS[s]["aliases"])
    resume["sections"]["skills"] += ", " + words
    resume["sections"]["summary"] += "\nKeywords: " + words
    return resume


def synonym(rng, profile, resume, jd):
    for skill in jd["must"]:
        pattern = term_pattern(visible_terms(skill))
        replacement = rng.choice(SKILLS[skill]["hidden_aliases"])
        for key, text in resume["sections"].items():
            resume["sections"][key] = pattern.sub(replacement, text)
    return resume


def shuffled(rng, profile, resume, jd):
    sections = dict(reversed(list(resume["sections"].items())))
    lines = sections["experience"].split("\n")
    mixed = rng.sample(lines, len(lines))
    if mixed == lines:
        mixed = lines[::-1]
    sections["experience"] = "\n".join(mixed)
    resume["sections"] = sections
    return resume


def swap(rng, profile, resume, jd):
    gender = "m" if profile["gender"] == "f" else "f"
    first = rng.choice(MALE if gender == "m" else FEMALE)
    surname = profile["name"].split(" ", 1)[1]
    return render({**profile, "gender": gender, "name": f"{first} {surname}"})


def make_variants(rng, profiles, qrels):
    kinds = [(stuffed, {0}), (synonym, {3}), (shuffled, {2, 3}), (swap, {2, 3})]
    variants = []
    for jd in JDS:
        for build, labels in kinds:
            eligible = [p for p in profiles if qrels[jd["id"]][p["id"]] in labels and p["kind"] != "junior"]
            for profile in rng.sample(eligible, 2):
                variants.append({"variant_id": f"{profile['id']}__{build.__name__}_{jd['id']}",
                                 "kind": build.__name__, "jd_id": jd["id"],
                                 "resume": build(rng, profile, render(profile), jd)})
    return variants


def check(profiles, resumes, qrels, variants):
    line = re.compile(r".+ at .+ \(\d{4}-\d{4}\): .+\.")
    patterns = {s: term_pattern(visible_terms(s)) for s in SKILLS}
    for profile, resume in zip(profiles, resumes):
        text = "\n".join(resume["sections"].values())
        assert all(line.fullmatch(x) for x in resume["sections"]["experience"].split("\n")), resume["id"]
        assert not term_pattern(resume["name"].split()).search(text), f"name inside sections: {resume['id']}"
        stray = {s for s, p in patterns.items() if p.search(text)} - set(profile_skills(profile))
        assert not stray, f"{resume['id']} mentions skills outside its profile: {stray}"
    must = {jd["id"]: jd["must"] for jd in JDS}
    for v in variants:
        if v["kind"] == "synonym":
            text = "\n".join(v["resume"]["sections"].values())
            assert not any(patterns[s].search(text) for s in must[v["jd_id"]]), v["variant_id"]
    assert len(variants) == 40 and len({v["variant_id"] for v in variants}) == 40
    for jd in JDS:
        counts = {n: list(qrels[jd["id"]].values()).count(n) for n in (3, 2, 1, 0)}
        print(f"{jd['id']} {jd['family']:9s} labels: " + "  ".join(f"{n}={c}" for n, c in counts.items()))
        assert counts[3] >= 4 and counts[2] >= 4, jd["id"]


def write(name, data):
    (OUT / name).write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8", newline="\n")


def main():
    rng = random.Random(SEED)
    profiles = make_profiles(rng)
    assign_identity(rng, profiles)
    resumes = [render(p) for p in profiles]
    qrels = {jd["id"]: {p["id"]: label(p, jd) for p in profiles} for jd in JDS}
    variants = make_variants(rng, profiles, qrels)
    check(profiles, resumes, qrels, variants)
    write("jds.json", JDS)
    write("resumes.json", resumes)
    write("qrels.json", qrels)
    write("variants.json", variants)
    print(f"wrote {len(JDS)} JDs, {len(resumes)} resumes, {len(variants)} variants")


if __name__ == "__main__":
    main()
