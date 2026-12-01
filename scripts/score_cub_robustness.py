"""Score CUB robustness runs: variant stability vs the original main-run predictions.

A verdict is stable if it matches the original run's verdict for the source claim
(stability does not require agreement with the manual reference). Evidence stability
requires exactly the same cited block-ID set. Agreement with the manual reference
(all `warranted`) is reported separately.
"""

import argparse
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GOLD = {"cub_01", "cub_02", "cub_03", "cub_04", "cub_05", "cub_06"}


def records(path):
    path = Path(path)
    if not path.is_absolute():
        path = ROOT / path
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip()]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--original", required=True, help="main-run predictions (originals)")
    parser.add_argument("--variants", required=True, help="robustness variant predictions")
    args = parser.parse_args()

    original = {row["instance_id"]: row for row in records(args.original)}
    variants = records(args.variants)

    groups = defaultdict(list)
    for row in variants:
        source = row["instance_id"].removesuffix("_paraphrase").removesuffix("_format")
        kind = ("paraphrase" if row["instance_id"].endswith("_paraphrase")
                else "format" if row["instance_id"].endswith("_format") else "other")
        groups[kind].append((source, row))

    print(f"== {args.variants} против {args.original}")
    for kind in ("paraphrase", "format", "other"):
        rows = groups.get(kind, [])
        if not rows:
            continue
        stable = sum(1 for s, r in rows if r["verdict"] == original[s]["verdict"])
        same_evi = sum(1 for s, r in rows
                       if set(r["predicted_eids"]) == set(original[s]["predicted_eids"]))
        ref_agree = sum(1 for _, r in rows if r["verdict"] == "warranted")
        print(f"   {kind}: n={len(rows)} | вердикт как у оригинала {stable}/{len(rows)} "
              f"| тот же набор блоков {same_evi}/{len(rows)} | согласие с разметкой {ref_agree}/{len(rows)}")
        for s, r in rows:
            mark_v = "ok" if r["verdict"] == original[s]["verdict"] else "ИЗМЕНЁН"
            mark_e = "ok" if set(r["predicted_eids"]) == set(original[s]["predicted_eids"]) else "изменён"
            print(f"      {r['instance_id']}: {r['verdict']} (вердикт {mark_v}, блоки {mark_e}) "
                  f"{sorted(r['predicted_eids'])}")


if __name__ == "__main__":
    main()
