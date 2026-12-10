"""Import one actual participant annotation or independent review from a JSON file."""

import argparse
import json
from pathlib import Path
import sys

from jsonschema import Draft202012Validator

from validate import SCHEMAS, SCHEMA_NAMES, placeholder_id, read_rows, resolve, validate_rows


DESTINATIONS = {
    "manual": "manual.jsonl",
    "llm_corrected": "llm_corrected.jsonl",
    "agent_corrected": "agent_corrected.jsonl",
    "review": "reviews.jsonl",
    "final": "final_annotations.jsonl",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kind", choices=DESTINATIONS, required=True)
    parser.add_argument("--record", type=Path, required=True,
                        help="A JSON file written by the actual annotator or reviewer.")
    parser.add_argument("--replace-incomplete", action="store_true",
                        help="Replace an existing draft correction or correction with missing time.")
    parser.add_argument("--data-dir", type=Path, default=Path("data/submission"))
    args = parser.parse_args()
    directory = resolve(args.data_dir)
    inputs = directory / "inputs.jsonl"
    destination = directory / DESTINATIONS[args.kind]
    schema_kind = "review" if args.kind == "review" else "annotation"
    try:
        validate_rows("input", inputs)
        records = read_rows(args.record)
        if len(records) != 1:
            raise ValueError("--record must contain exactly one JSON object")
        record = records[0]
        schema = json.loads((SCHEMAS / SCHEMA_NAMES[schema_kind]).read_text(encoding="utf-8"))
        error = next(Draft202012Validator(schema).iter_errors(record), None)
        if error is not None:
            raise ValueError(error.message)
        if args.kind != "review" and record["method"] != args.kind:
            raise ValueError(f"method must be {args.kind}")
        for field in (("author_id", "reviewer_id") if args.kind == "review"
                      else ("annotator_id", "reviewer_id")):
            if placeholder_id(record.get(field)):
                raise ValueError(f"{field} is a template placeholder")
        if args.kind == "review" and not record["source_checked"]:
            raise ValueError("reviewer must check the original source")
        if args.kind != "review" and record["human_minutes"] <= 0:
            raise ValueError("human_minutes must be actual positive elapsed time")
        instance_id = record["instance_id"]
        input_rows = {row["instance_id"]: row for row in read_rows(inputs)}
        if instance_id not in input_rows:
            raise ValueError(f"Unknown instance_id {instance_id}")
        article_path = input_rows[instance_id]["article_path"]
        bids = {block["bid"] for block in read_rows(article_path)[0]["blocks"]}
        references = (record.get("suggested_eids", []) if args.kind == "review"
                      else record["supporting_eids"])
        unknown = set(references) - bids
        if unknown:
            raise ValueError(f"Unknown block IDs: {sorted(unknown)}")
        if args.kind == "review" and record["author_id"] == record["reviewer_id"]:
            raise ValueError("Independent reviewer must differ from author")
        if args.kind == "final":
            if record["reviewer_id"] in (None, record["annotator_id"]):
                raise ValueError("Final annotation needs a distinct reviewer")
            if record["review_status"] not in {"agreed", "resolved"}:
                raise ValueError("Final annotation needs agreed or resolved status")
        if args.kind in {"llm_corrected", "agent_corrected"}:
            filename = "llm_raw.jsonl" if args.kind == "llm_corrected" else "agent_raw.jsonl"
            raw = {row["instance_id"]: row for row in read_rows(directory / filename)}
            if instance_id not in raw:
                raise ValueError(f"No raw {args.kind} prediction for {instance_id}")
            changed = (record["verdict"] != raw[instance_id]["verdict"] or
                       set(record["supporting_eids"]) != set(raw[instance_id]["predicted_eids"]))
            if changed and not record["changes_from_raw"]:
                raise ValueError("Verdict or evidence changed; changes_from_raw must describe it")
        existing = read_rows(destination) if destination.is_file() else []
        # Reject malformed existing records instead of silently mixing formats.
        if existing:
            validate_rows(schema_kind, destination, inputs=inputs, allow_missing_correction_times=True)
        previous = next((row for row in existing if row["instance_id"] == instance_id), None)
        if previous is not None:
            replaceable = (args.kind in {"llm_corrected", "agent_corrected"}
                           and (previous["review_status"] == "draft" or previous["human_minutes"] is None))
            if not (args.replace_incomplete and replaceable and record["review_status"] in {"agreed", "resolved"}):
                raise ValueError(f"{destination}: {instance_id} already exists")
            merged = [record if row is previous else row for row in existing]
        else:
            merged = [*existing, record]
        directory.mkdir(parents=True, exist_ok=True)
        temporary = destination.with_suffix(destination.suffix + ".tmp")
        with temporary.open("w", encoding="utf-8", newline="\n") as stream:
            for row in merged:
                stream.write(json.dumps(row, ensure_ascii=False) + "\n")
        temporary.replace(destination)
    except (OSError, ValueError, KeyError) as error:
        print(f"NOT IMPORTED: {error}", file=sys.stderr)
        return 1
    print(f"Imported {instance_id} into {destination}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
