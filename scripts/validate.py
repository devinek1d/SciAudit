"""Validate paper JSON, claim input JSONL, or prediction JSONL."""

import argparse
from functools import lru_cache
import json
from pathlib import Path
import sys

from jsonschema.validators import validator_for


ROOT = Path(__file__).resolve().parents[1]
SCHEMAS = ROOT / "schemas"


def read_object(text):
    def pairs_to_object(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"duplicate JSON key {key!r}")
            result[key] = value
        return result

    def reject_constant(value):
        raise ValueError(f"non-JSON constant {value!r}")

    value = json.loads(text, object_pairs_hook=pairs_to_object, parse_constant=reject_constant)
    if not isinstance(value, dict):
        raise ValueError("expected a JSON object")
    return value


def read_json(path):
    try:
        return read_object(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as error:
        raise ValueError(f"{path}: {error}") from error


def read_jsonl(path):
    try:
        lines = path.read_text(encoding="utf-8-sig").splitlines()
    except (OSError, ValueError) as error:
        raise ValueError(f"{path}: {error}") from error
    records = []
    for line_no, line in enumerate(lines, 1):
        if line.strip():
            location = f"{path}:{line_no}"
            try:
                records.append((location, read_object(line)))
            except ValueError as error:
                raise ValueError(f"{location}: {error}") from error
    if not records:
        raise ValueError(f"{path}: no records")
    return records


@lru_cache(maxsize=None)
def schema_validator(name):
    schema = read_json(SCHEMAS / f"{name}.schema.json")
    validator_cls = validator_for(schema)
    validator_cls.check_schema(schema)
    return validator_cls(schema)


def check_schema(record, name, location):
    errors = sorted(schema_validator(name).iter_errors(record), key=lambda error: error.json_path)
    if errors:
        detail = "; ".join(f"{e.json_path}: {e.message}" for e in errors)
        raise ValueError(f"{location}: {detail}")


def unique_ids(blocks, location):
    ids = set()
    for block in blocks:
        bid = block["bid"]
        if bid in ids:
            raise ValueError(f"{location}: duplicate bid {bid!r}")
        ids.add(bid)
    return ids


def paper_data(path):
    paper = read_json(path)
    check_schema(paper, "paper", path)
    return paper, unique_ids(paper["blocks"], path)


def resolve_article_path(value, root):
    root = root.resolve()
    relative = Path(value)
    if relative.is_absolute() or "\\" in value or ":" in value:
        raise ValueError(f"article_path must be repository-relative: {value!r}")
    path = (root / relative).resolve()
    if not path.is_relative_to(root):
        raise ValueError(f"article_path must stay inside the repository: {value!r}")
    return path


def indexed_rows(path, schema):
    records = {}
    for location, record in read_jsonl(path):
        check_schema(record, schema, location)
        identifier = record["instance_id"]
        if identifier in records:
            raise ValueError(f"{location}: duplicate instance_id {identifier!r}")
        records[identifier] = (location, record)
    return records


def inputs_and_bids(path, root=ROOT):
    records = indexed_rows(path, "claim_input")
    used_papers, allowed_by_instance = {}, {}
    for identifier, (location, record) in records.items():
        try:
            article_path = resolve_article_path(record["article_path"], root)
        except ValueError as error:
            raise ValueError(f"{location}: {error}") from error
        if article_path not in used_papers:
            used_papers[article_path] = paper_data(article_path)
        paper, block_ids = used_papers[article_path]
        if record["paper_id"] != paper["paper_id"]:
            raise ValueError(
                f"{location}: paper_id {record['paper_id']!r} does not match article {paper['paper_id']!r}"
            )
        allowed_by_instance[identifier] = block_ids
    return records, allowed_by_instance


def check_evidence_ids(record, field, allowed_by_instance, location):
    identifier = record["instance_id"]
    if identifier not in allowed_by_instance:
        raise ValueError(f"{location}: unknown instance_id {identifier!r}")
    unknown = set(record.get(field, [])) - allowed_by_instance[identifier]
    if unknown:
        raise ValueError(f"{location}: {field} not found in the cited paper: {', '.join(sorted(unknown))}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kind", choices=("paper", "input", "prediction"), required=True)
    parser.add_argument("--path", type=Path, required=True)
    parser.add_argument("--inputs", type=Path, help="Companion input JSONL (required for predictions).")
    parser.add_argument("--root", type=Path, default=ROOT, help="Root for repository-relative article_path values.")
    args = parser.parse_args(argv)
    if args.kind == "prediction" and args.inputs is None:
        parser.error("--inputs is required for prediction validation (to resolve real paper IDs)")
    try:
        if args.kind == "paper":
            paper, bids = paper_data(args.path)
            print(f"OK: {paper['paper_id']} ({len(bids)} unique blocks)")
        elif args.kind == "input":
            records, _ = inputs_and_bids(args.path, args.root)
            print(f"OK: {len(records)} claims and their paper references")
        else:
            _, allowed = inputs_and_bids(args.inputs, args.root)
            records = indexed_rows(args.path, "prediction")
            for location, record in records.values():
                check_evidence_ids(record, "predicted_eids", allowed, location)
            print(f"OK: {len(records)} predictions and their evidence references")
    except ValueError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
