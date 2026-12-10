"""Report completeness and validity of the course submission without filling missing work."""

import argparse
from collections import Counter
import json
from pathlib import Path
import sys

from validate import ROOT, read_rows, resolve, validate_rows


FILES = {
    "manual.jsonl": ("annotation", "manual"),
    "llm_raw.jsonl": ("prediction", None),
    "llm_corrected.jsonl": ("annotation", "llm_corrected"),
    "agent_raw.jsonl": ("prediction", None),
    "agent_corrected.jsonl": ("annotation", "agent_corrected"),
    "reviews.jsonl": ("review", None),
    "final_annotations.jsonl": ("annotation", "final"),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=Path("data/submission"))
    parser.add_argument("--allow-missing-correction-times", action="store_true",
                        help="Check records with unknown individual correction times. The course schema still requires actual times.")
    args = parser.parse_args()
    directory = resolve(args.data_dir)
    inputs = directory / "inputs.jsonl"
    try:
        validate_rows("input", inputs)
        input_rows = read_rows(inputs)
    except (OSError, ValueError, KeyError) as error:
        print(f"INVALID inputs: {error}", file=sys.stderr)
        return 1
    expected = {row["instance_id"] for row in input_rows}
    counts = Counter(row["paper_id"] for row in input_rows)
    print(f"Inputs: {len(expected)} claims across {len(counts)} paper(s): {dict(counts)}")
    problems = []
    sources = directory / "paper_sources.jsonl"
    if not sources.is_file():
        problems.append("paper_sources.jsonl: missing")
    else:
        try:
            rows = read_rows(sources)
            source_ids = {row["paper_id"] for row in rows}
            if len(source_ids) != len(rows):
                problems.append("paper_sources.jsonl: duplicate paper_id")
            for paper_id in counts:
                if paper_id not in source_ids:
                    problems.append(f"paper_sources.jsonl: missing {paper_id}")
                else:
                    row = next(row for row in rows if row["paper_id"] == paper_id)
                    if not all(row.get(field) for field in ("title", "source", "authors", "year")):
                        problems.append(f"paper_sources.jsonl: incomplete citation for {paper_id}")
        except (OSError, ValueError, KeyError) as error:
            problems.append(f"paper_sources.jsonl: {error}")
    for filename, (kind, method) in FILES.items():
        path = directory / filename
        if not path.is_file():
            problems.append(f"{filename}: missing")
            continue
        try:
            validate_rows(kind, path, inputs=inputs,
                          allow_missing_correction_times=args.allow_missing_correction_times)
            rows = read_rows(path)
            found = {row["instance_id"] for row in rows}
            missing = sorted(expected - found)
            if missing:
                problems.append(f"{filename}: missing {len(missing)} IDs: {', '.join(missing)}")
            if method:
                incorrect = sorted(row["instance_id"] for row in rows if row["method"] != method)
                if incorrect:
                    problems.append(f"{filename}: wrong method for {', '.join(incorrect)}")
            print(f"{filename}: {len(rows)}/{len(expected)} valid records")
            if method in {"llm_corrected", "agent_corrected"}:
                unavailable = sum(row["human_minutes"] is None for row in rows)
                drafts = sum(row["review_status"] == "draft" for row in rows)
                if unavailable or drafts:
                    print(f"  {unavailable} missing individual times; {drafts} draft corrections")
                if drafts and not args.allow_missing_correction_times:
                    problems.append(f"{filename}: {drafts} corrections await participant confirmation")
        except (OSError, ValueError, KeyError) as error:
            problems.append(f"{filename}: {error}")
    if problems:
        print("\nOutstanding or invalid:")
        for problem in problems:
            print(f"- {problem}")
        return 1
    if args.allow_missing_correction_times:
        print("Structural check passed. Missing correction times and draft statuses remain as reported above.")
    else:
        print("Submission data are complete and structurally valid. Human provenance still requires review.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
