"""Score CUB predictions (baseline/agent) against the manual gold annotations.

Reports verdict agreement and exact-block evidence precision/recall, matching the
metric definitions used in reports/report.md for the first article.
"""

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GOLD = {  # From the preliminary labels in data/review/cub_author_labels.jsonl.
    "cub_01": {"b013"},
    "cub_02": {"b079", "b080"},
    "cub_03": {"b042", "b043"},
    "cub_04": {"b047", "b048"},
    "cub_05": {"b035", "b066"},
    "cub_06": {"b110"},
}


def records(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines()
            if line.strip()]


def score(path):
    rows = records(path)
    rows = [row for row in rows if row["instance_id"] in GOLD]
    if not rows:
        return None
    agree = sum(1 for row in rows if row["verdict"] == "warranted")
    cited = [eid for row in rows for eid in row["predicted_eids"]]
    hits = [eid for row in rows for eid in row["predicted_eids"] if eid in GOLD[row["instance_id"]]]
    ref_total = sum(len(ids) for ids in GOLD.values())
    return {
        "n": len(rows),
        "verdict_agreement": f"{agree}/{len(rows)} ({agree / len(rows):.1%})",
        "evidence_precision": f"{len(hits)}/{len(cited)} ({len(hits) / len(cited):.1%})" if cited else "n/a",
        "evidence_recall": f"{len(hits)}/{ref_total} ({len(hits) / ref_total:.1%})",
        "verdicts": {row["instance_id"]: row["verdict"] for row in rows},
        "cited": {row["instance_id"]: row["predicted_eids"] for row in rows},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+", type=Path)
    args = parser.parse_args()
    for path in args.paths:
        result = score(path if path.is_absolute() else ROOT / path)
        print(f"== {path}")
        if result is None:
            print("   нет записей по CUB")
            continue
        for key in ("n", "verdict_agreement", "evidence_precision", "evidence_recall"):
            print(f"   {key}: {result[key]}")
        print(f"   verdicts: {result['verdicts']}")
        print(f"   cited: {result['cited']}")


if __name__ == "__main__":
    main()
