"""Benchmark entry point: python run.py --data DIR --rankers all|bm25,graph"""
import argparse
import importlib.util
import json
import math
from pathlib import Path

import rankers


def load_json(data_dir, name):
    return json.loads((Path(data_dir) / name).read_text(encoding="utf-8"))


def ndcg_at_10(ranked_ids, labels):
    def dcg(rels):
        return sum((2**rel - 1) / math.log2(i + 2) for i, rel in enumerate(rels[:10]))

    ideal = dcg(sorted(labels.values(), reverse=True))
    return dcg([labels.get(rid, 0) for rid in ranked_ids]) / ideal if ideal else 0.0


def basic_run(data_dir, ranker_names):
    """Fallback used until eval/harness.py exists."""
    jds = load_json(data_dir, "jds.json")
    qrels = load_json(data_dir, "qrels.json")
    resumes = [
        {k: v for k, v in r.items() if k not in ("name", "gender")}
        for r in load_json(data_dir, "resumes.json")
    ]
    for name in ranker_names:
        module = rankers.load(name)
        if module is None:
            continue
        try:
            scores = [
                ndcg_at_10([row["id"] for row in module.rank(jd, resumes)], qrels[jd["id"]])
                for jd in jds
            ]
            print(f"{name}: mean nDCG@10 = {sum(scores) / len(scores):.3f}")
        except Exception as exc:
            print(f"error: ranker '{name}' failed: {type(exc).__name__}: {exc}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", required=True)
    parser.add_argument("--rankers", default="all")
    parser.add_argument("--out", default="results")
    parser.add_argument("--skip-robustness", action="store_true")
    args = parser.parse_args()

    names = rankers.RANKERS if args.rankers == "all" else args.rankers.split(",")

    if importlib.util.find_spec("eval.harness"):
        from eval import harness

        if hasattr(harness, "run_all"):
            harness.run_all(args.data, names, args.out, args.skip_robustness)
            return

    basic_run(args.data, names)


if __name__ == "__main__":
    main()
