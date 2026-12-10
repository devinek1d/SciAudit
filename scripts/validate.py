"""Validate SciAudit JSON files and references to full-paper block IDs."""

import argparse
import json
from pathlib import Path
import re
import sys

from jsonschema import Draft202012Validator


ROOT = Path(__file__).resolve().parents[1]
SCHEMAS = ROOT / "schemas"
SCHEMA_NAMES = {
    "paper": "paper.schema.json",
    "input": "claim_input.schema.json",
    "prediction": "prediction.schema.json",
    "annotation": "student_annotation.schema.json",
    "review": "review.schema.json",
}


def placeholder_id(value):
    if value is None:
        return False
    return bool(re.fullmatch(r"(?:student|participant|user)[_-]?\d+|(?:todo|tbd|unknown|placeholder)",
                             value.strip(), re.IGNORECASE))


def resolve(path):
    path = Path(path)
    return path if path.is_absolute() else ROOT / path


def read_rows(path):
    path = resolve(path)
    if path.suffix.lower() == ".jsonl":
        rows = []
        for number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
            if line.strip():
                try:
                    rows.append(json.loads(line))
                except json.JSONDecodeError as error:
                    raise ValueError(f"{path}:{number}: {error}") from error
        return rows
    return [json.loads(path.read_text(encoding="utf-8-sig"))]


def validate_rows(kind, path, *, inputs=None, allow_missing_correction_times=False):
    """Return the number of records, or raise ValueError with a useful location."""
    schema = json.loads((SCHEMAS / SCHEMA_NAMES[kind]).read_text(encoding="utf-8"))
    checker = Draft202012Validator(schema)
    rows = read_rows(path)
    if not rows:
        raise ValueError(f"{path}: no records")
    keys = set()
    input_rows = None
    papers = {}
    if inputs is not None:
        input_rows = {row["instance_id"]: row for row in read_rows(inputs)}
        if len(input_rows) != len(read_rows(inputs)):
            raise ValueError(f"{inputs}: duplicate instance_id")
    for number, row in enumerate(rows, 1):
        missing_correction_time = (allow_missing_correction_times and kind == "annotation" and isinstance(row, dict)
                                   and row.get("method") in {"llm_corrected", "agent_corrected"}
                                   and "human_minutes" in row and row["human_minutes"] is None)
        errors = checker.iter_errors(row)
        error = next((error for error in errors
                      if not (missing_correction_time and error.validator == "type"
                              and list(error.path) == ["human_minutes"])), None)
        if error is not None:
            location = ".".join(map(str, error.absolute_path)) or "record"
            raise ValueError(f"{path}:{number}: {location}: {error.message}")
        key = row.get("instance_id", row.get("paper_id"))
        if key in keys:
            raise ValueError(f"{path}:{number}: duplicate ID {key}")
        keys.add(key)
        if kind == "paper":
            bids = [block["bid"] for block in row["blocks"]]
            if len(set(bids)) != len(bids):
                raise ValueError(f"{path}:{number}: duplicate block ID")
        if kind in {"annotation", "review"}:
            fields = (("author_id", "reviewer_id") if kind == "review"
                      else ("annotator_id", "reviewer_id"))
            for field in fields:
                if placeholder_id(row.get(field)):
                    raise ValueError(f"{path}:{number}: {field} is a template placeholder")
            if kind == "annotation" and not missing_correction_time and row["human_minutes"] <= 0:
                raise ValueError(f"{path}:{number}: human_minutes must be actual positive elapsed time")
            if kind == "review" and not row["source_checked"]:
                raise ValueError(f"{path}:{number}: reviewer has not checked the source")
        if kind == "input":
            article_path = row["article_path"]
            if article_path not in papers:
                article = read_rows(article_path)
                if len(article) != 1:
                    raise ValueError(f"{article_path}: expected one paper")
                validate_rows("paper", article_path)
                papers[article_path] = article[0]
            if papers[article_path]["paper_id"] != row["paper_id"]:
                raise ValueError(f"{path}:{number}: paper_id differs from {article_path}")
        if kind in {"prediction", "annotation", "review"} and input_rows is not None:
            if key not in input_rows:
                raise ValueError(f"{path}:{number}: unknown instance_id {key}")
            if kind != "review":
                article_path = input_rows[key]["article_path"]
                if article_path not in papers:
                    papers[article_path] = read_rows(article_path)[0]
                bids = {block["bid"] for block in papers[article_path]["blocks"]}
                field = "predicted_eids" if kind == "prediction" else "supporting_eids"
                unknown = set(row[field]) - bids
                if unknown:
                    raise ValueError(f"{path}:{number}: unknown block IDs {sorted(unknown)}")
            else:
                if row["author_id"] == row["reviewer_id"]:
                    raise ValueError(f"{path}:{number}: author and independent reviewer are the same")
                if "suggested_eids" in row:
                    article_path = input_rows[key]["article_path"]
                    if article_path not in papers:
                        papers[article_path] = read_rows(article_path)[0]
                    bids = {block["bid"] for block in papers[article_path]["blocks"]}
                    unknown = set(row["suggested_eids"]) - bids
                    if unknown:
                        raise ValueError(f"{path}:{number}: unknown block IDs {sorted(unknown)}")
            if kind == "annotation" and row["method"] == "final":
                if row["reviewer_id"] in (None, row["annotator_id"]):
                    raise ValueError(f"{path}:{number}: final needs a distinct reviewer")
                if row["review_status"] not in {"agreed", "resolved"}:
                    raise ValueError(f"{path}:{number}: final review is not agreed or resolved")
    return len(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kind", choices=SCHEMA_NAMES, required=True)
    parser.add_argument("--path", type=Path, required=True)
    parser.add_argument("--inputs", type=Path,
                        help="Required for prediction, annotation and review reference checks.")
    args = parser.parse_args()
    if args.kind in {"prediction", "annotation", "review"} and args.inputs is None:
        parser.error("--inputs is required for ID and evidence reference checks")
    try:
        count = validate_rows(args.kind, args.path, inputs=args.inputs)
    except (OSError, ValueError, KeyError) as error:
        print(f"INVALID: {error}", file=sys.stderr)
        return 1
    print(f"Valid {args.kind}: {count} record(s) in {args.path}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
