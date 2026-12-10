"""Score paired raw baseline and agent predictions against agreed annotations."""

import argparse
from collections import Counter
import json
from pathlib import Path


METHODS = ("llm", "agent")


def rows(path):
    result = {}
    with path.open(encoding="utf-8") as file:
        for line_num, line in enumerate(file, 1):
            if not line.strip():
                continue
            row = json.loads(line)
            key = row["instance_id"]
            if key in result:
                raise ValueError(f"{path}:{line_num}: duplicate {key}")
            result[key] = row
    if not result:
        raise ValueError(f"{path}: no records")
    return result


def compare(raw, target):
    tp = found = expected = correct = 0
    confusion = Counter()
    for key, ref in target.items():
        pred = raw[key]
        a, b = set(pred["predicted_eids"]), set(ref["supporting_eids"])
        tp += len(a & b)
        found += len(a)
        expected += len(b)
        correct += pred["verdict"] == ref["verdict"]
        confusion[(ref["verdict"], pred["verdict"])] += 1
    return {
        "verdict_accuracy": [correct, len(target)],
        "evidence_precision": [tp, found],
        "evidence_recall": [tp, expected],
        "verdict_confusion": [
            {"reference": g, "predicted": p, "count": n}
            for (g, p), n in sorted(confusion.items())
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=Path("data/submission"))
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    base = args.data_dir
    try:
        cases = rows(base / "inputs.jsonl")
        target = rows(base / "final_annotations.jsonl")
        if cases.keys() != target.keys():
            raise ValueError("final_annotations IDs must match submission inputs")
        if any(r["method"] != "final" or r["review_status"] not in {"agreed", "resolved"}
               or not r["reviewer_id"] or r["reviewer_id"] == r["annotator_id"]
               for r in target.values()):
            raise ValueError("final_annotations must contain agreed/resolved records with two distinct participant IDs")
        paper_ids = sorted({r["paper_id"] for r in cases.values()})
        result = {}
        for method in METHODS:
            raw = rows(base / f"{method}_raw.jsonl")
            corrected = rows(base / f"{method}_corrected.jsonl")
            if raw.keys() != cases.keys() or corrected.keys() != cases.keys():
                raise ValueError(f"{method}: IDs must match submission inputs")
            groups = {
                paper: {key: target[key] for key, case in cases.items() if case["paper_id"] == paper}
                for paper in paper_ids
            }
            result[method] = {}
            for paper, subset in groups.items():
                comparison = compare(raw, subset)
                comparison["human_review"] = {
                    "n": len(subset),
                    "changed_verdict": sum(raw[k]["verdict"] != corrected[k]["verdict"] for k in subset),
                    "changed_evidence_set": sum(
                        set(raw[k]["predicted_eids"]) != set(corrected[k]["supporting_eids"]) for k in subset
                    ),
                    "mean_minutes": sum(corrected[k]["human_minutes"] for k in subset) / len(subset),
                }
                result[method][paper] = comparison
    except (OSError, ValueError, KeyError) as err:
        parser.exit(1, f"Cannot score: {err}\n")
    output = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    if args.output:
        args.output.write_text(output, encoding="utf-8")
    else:
        print(output, end="")


if __name__ == "__main__":
    main()
