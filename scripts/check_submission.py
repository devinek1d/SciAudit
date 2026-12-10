"""Check the team submission inventory, schema, claim coverage and review links."""

import argparse
from collections import Counter
from pathlib import Path
import sys

from validate import ROOT, check_evidence_ids, indexed_rows, inputs_and_bids, read_jsonl


SPECS = {
    "manual.jsonl": ("student_annotation", "manual", "supporting_eids"),
    "llm_raw.jsonl": ("prediction", None, "predicted_eids"),
    "agent_raw.jsonl": ("prediction", None, "predicted_eids"),
    "llm_corrected.jsonl": ("student_annotation", "llm_corrected", "supporting_eids"),
    "agent_corrected.jsonl": ("student_annotation", "agent_corrected", "supporting_eids"),
    "reviews.jsonl": ("review", None, "suggested_eids"),
    "final_annotations.jsonl": ("student_annotation", "final", "supporting_eids"),
}


def source_ids(path, required_ids):
    ids = set()
    for location, record in read_jsonl(path):
        for key in ("paper_id", "title", "source"):
            if not isinstance(record.get(key), str) or not record[key].strip():
                raise ValueError(f"{location}: missing {key} as nonempty text")
        if not isinstance(record.get("authors"), list) or not record["authors"]:
            raise ValueError(f"{location}: missing authors")
        if type(record.get("year")) is not int:
            raise ValueError(f"{location}: missing publication year")
        pid = record["paper_id"]
        if pid in required_ids and (not isinstance(record.get("version"), str) or not record["version"].strip()):
            raise ValueError(f"{location}: missing version as nonempty text for submitted paper {pid!r}")
        if pid in ids:
            raise ValueError(f"{location}: duplicate paper_id {pid!r}")
        ids.add(pid)
    return ids


def fmt_ids(ids):
    return ", ".join(sorted(ids))


def check_submission(data_dir, root=ROOT, team_size=None):
    errors, ready = [], []
    team_size = team_size or 2
    inputs, allowed = {}, {}
    try:
        inputs, allowed = inputs_and_bids(data_dir / "inputs.jsonl", root)
        ready.append(f"inputs.jsonl: {len(inputs)} claims")
        by_paper = Counter(record["paper_id"] for _, record in inputs.values())
        if len(inputs) < team_size * 6 or len(by_paper) < team_size:
            errors.append(f"inputs.jsonl: need at least {team_size * 6} claims on {team_size} distinct papers")
        for paper_id, count in by_paper.items():
            if count < 6:
                errors.append(f"inputs.jsonl: {paper_id} has {count} claims; need at least 6")
        for location, record in inputs.values():
            if not record["claim"].get("source_location", "").strip():
                errors.append(f"{location}: claim.source_location is missing")
    except ValueError as error:
        errors.append(str(error))
    try:
        required_ids = {record["paper_id"] for _, record in inputs.values()}
        ids = source_ids(data_dir / "paper_sources.jsonl", required_ids)
        missing = required_ids - ids
        if missing:
            errors.append(f"paper_sources.jsonl: missing metadata for {fmt_ids(missing)}")
        else:
            ready.append(f"paper_sources.jsonl: {len(ids)} paper records")
    except ValueError as error:
        errors.append(str(error))

    loaded = {}
    for name, (schema, method, eid_field) in SPECS.items():
        start_errors = len(errors)
        try:
            records = indexed_rows(data_dir / name, schema)
        except ValueError as error:
            errors.append(str(error))
            continue
        if inputs:
            absent, extra = inputs.keys() - records.keys(), records.keys() - inputs.keys()
            if absent:
                errors.append(f"{name}: missing instances: {fmt_ids(absent)}")
            if extra:
                errors.append(f"{name}: unexpected instances: {fmt_ids(extra)}")
        for identifier, (location, record) in records.items():
            if identifier in allowed:
                try:
                    check_evidence_ids(record, eid_field, allowed, location)
                except ValueError as error:
                    errors.append(str(error))
            if method and record["method"] != method:
                errors.append(f"{location}: expected method={method}")
            if method and not record["supporting_eids"] and record["verdict"] != "insufficient":
                errors.append(f"{location}: a non-insufficient human verdict needs cited evidence")
            if method == "manual" and record["changes_from_raw"]:
                errors.append(f"{location}: manual annotations must not list model changes")
            if schema == "review":
                if record["author_id"] == record["reviewer_id"] or not record["source_checked"]:
                    errors.append(f"{location}: requires a different reviewer who checked the source")
            if method == "final":
                if not record["reviewer_id"] or record["reviewer_id"] == record["annotator_id"]:
                    errors.append(f"{location}: final annotation requires a different reviewer")
                if record["review_status"] not in ("agreed", "resolved"):
                    errors.append(f"{location}: final annotation requires agreed or resolved status")
        loaded[name] = records
        if len(errors) == start_errors:
            ready.append(f"{name}: {len(records)} records")

    manual = loaded.get("manual.jsonl", {})
    reviews = loaded.get("reviews.jsonl", {})
    final = loaded.get("final_annotations.jsonl", {})
    if manual:
        counts = Counter(record["annotator_id"] for _, record in manual.values())
        if len(counts) < team_size or any(count < 6 for count in counts.values()):
            errors.append("manual.jsonl: need at least 6 annotated claims per team member")
    for identifier in manual.keys() & reviews.keys():
        author = manual[identifier][1]["annotator_id"]
        review = reviews[identifier][1]
        if review["author_id"] != author:
            errors.append(f"reviews.jsonl: author_id does not match the manual author for {identifier}")
        if identifier in final:
            result = final[identifier][1]
            if result["reviewer_id"] != review["reviewer_id"] or result["annotator_id"] != author:
                errors.append(f"final_annotations.jsonl: author/reviewer mismatch for {identifier}")
    for method in ("llm", "agent"):
        raw = loaded.get(f"{method}_raw.jsonl", {})
        corrected = loaded.get(f"{method}_corrected.jsonl", {})
        for identifier in raw.keys() & corrected.keys():
            model, human = raw[identifier][1], corrected[identifier][1]
            changed = model["verdict"] != human["verdict"] or set(model["predicted_eids"]) != set(human["supporting_eids"])
            if changed and not human["changes_from_raw"]:
                errors.append(f"{method}_corrected.jsonl: record the changes_from_raw for {identifier}")
    return ready, errors


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, required=True)
    parser.add_argument("--root", type=Path, default=ROOT, help="Root for repository-relative article_path values.")
    parser.add_argument("--team-size", type=int, choices=(2, 3), help="Defaults to the minimum team size of two.")
    args = parser.parse_args(argv)
    ready, errors = check_submission(args.data_dir, args.root, args.team_size)
    for result in ready:
        print(f"OK: {result}")
    for error in errors:
        print(f"INCOMPLETE: {error}", file=sys.stderr)
    if errors:
        print("Submission is not complete. Human times and reviewer decisions must come from the participants.", file=sys.stderr)
        return 1
    print("Submission JSONL inventory and references passed. This does not certify the human work itself.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
