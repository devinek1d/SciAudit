"""Verify the frozen inputs and raw logs, then compute the reported metrics."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re

from jsonschema import ValidationError, validate


DATA = Path("data")
HOLDOUT = DATA / "holdout"
ROBUSTNESS = DATA / "robustness"
SUBMISSION = DATA / "submission"
LOGS = Path("logs")
SCHEMA = json.loads(Path("schemas/prediction.schema.json").read_bytes())


def load(path):
    return json.loads(Path(path).read_bytes())


def indexed(path, key="instance_id"):
    rows = [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line]
    result = {row[key]: row for row in rows}
    assert len(result) == len(rows), f"Duplicate {key} in {path}"
    return result


def verify_variants(directory, variant_file):
    originals = indexed(directory / "original_inputs.jsonl")
    cases = indexed(directory / variant_file)
    manifest = indexed(directory / "manifest.jsonl", "variant_instance_id")
    assert len(originals) == 6 and len(cases) == 12 and cases.keys() == manifest.keys()
    by_original = Counter()
    for variant_id, entry in manifest.items():
        original, variant = originals[entry["source_instance_id"]], cases[variant_id]
        transformation = entry["transformation"]
        by_original[(original["instance_id"], transformation)] += 1
        assert original["paper_id"] == variant["paper_id"]
        assert variant["article_path"] == entry["article_path"]
        if transformation == "claim_paraphrase":
            assert original["article_path"] == variant["article_path"]
            before = original["claim"]["text"]
            after = variant["claim"]["text"]
            assert before != after
            assert {**original["claim"], "text": after} == variant["claim"]
            assert Counter(re.findall(r"\d+(?:\.\d+)?", before)) == Counter(
                re.findall(r"\d+(?:\.\d+)?", after)
            ), f"Numerical content changed for {variant_id}"
        else:
            assert transformation == "article_format"
            assert original["claim"] == variant["claim"]
            assert original["article_path"] != variant["article_path"]
            before, after = load(original["article_path"]), load(variant["article_path"])
            assert before != after
            for original_block, variant_block in zip(before["blocks"], after["blocks"], strict=True):
                if original_block["kind"] == "table":
                    assert original_block == variant_block, "Table alignment changed"
            for article in (before, after):
                for block in article["blocks"]:
                    block["text"] = block["text"].split()
            assert before == after, f"Content or block IDs changed for {variant_id}"
    assert len(by_original) == 12 and all(count == 1 for count in by_original.values())
    return originals, cases


def verify_inputs():
    freeze = load(HOLDOUT / "freeze.json")
    for filename, digest in freeze["sha256"].items():
        assert sha256(Path(filename).read_bytes()).hexdigest() == digest, f"Changed file: {filename}"
    alfarra, alfarra_variants = verify_variants(ROBUSTNESS, "variant_inputs.jsonl")
    cub, cub_variants = verify_variants(DATA / "robustness-cub", "qwen_variant_inputs.jsonl")
    team = indexed(SUBMISSION / "inputs.jsonl")
    assert len(team) == 12 and alfarra | cub == team
    input_schema = load("schemas/claim_input.schema.json")
    paper_schema = load("schemas/paper.schema.json")
    papers = {}
    for row in [*team.values(), *alfarra_variants.values(), *cub_variants.values()]:
        validate(row, input_schema)
        path = row["article_path"]
        if path not in papers:
            article = load(path)
            validate(article, paper_schema)
            assert len({block["bid"] for block in article["blocks"]}) == len(article["blocks"])
            papers[path] = article
        assert row["paper_id"] == papers[path]["paper_id"]
    return freeze["model"], alfarra, alfarra_variants


def audit_run(inputs, model, log_dir, output_path, agent):
    log_dir = LOGS / log_dir
    request_rows = indexed(log_dir / "requests.jsonl") if not agent else {}
    observations = {}
    invalid_citations = {}
    invalid_responses = {}
    for number, (case_id, entry) in enumerate(inputs.items(), 1):
        article = load(entry["article_path"])
        blocks = {block["bid"]: block for block in article["blocks"]}
        reformatted_ids = set()
        article_path = Path(entry["article_path"])
        if article_path.parent in {ROBUSTNESS / "papers", DATA / "robustness-cub/papers"}:
            original_blocks = load(DATA / "papers" / article_path.name)["blocks"]
            reformatted_ids = {block["bid"] for block in original_blocks
                               if block["text"] != blocks[block["bid"]]["text"]}
            assert reformatted_ids
        if agent:
            search = indexed(log_dir / f"{number:03d}-search.jsonl", "stage")
            primary = [row["bid"] for row in search["draft"]["ranked"]]
            extra = [row["bid"] for row in search["verification"]["ranked"]]
            assert not set(primary) & set(extra)
            assert search["draft"]["query"] == entry["claim"]["text"]
            for stage in ("draft", "verify"):
                filename = log_dir / f"{number:03d}-{stage}-request.jsonl"
                request = load(filename)
                message = json.loads(request["messages"][1]["content"])
                assert message["instance_id"] == case_id
                assert message["claim"] == entry["claim"]["text"]
                retrieved_blocks = message["retrieved_blocks"]
                assert all(block == blocks[block["bid"]] for block in retrieved_blocks)
                if reformatted_ids:
                    assert reformatted_ids & {block["bid"] for block in retrieved_blocks}
                assert len(retrieved_blocks) <= (10 if stage == "draft" else 16)
                assert [block["bid"] for block in retrieved_blocks] == (
                    primary if stage == "draft" else primary + extra
                )
                assert request["model"] == model
                if stage == "verify":
                    draft_path = log_dir / f"{number:03d}-draft-response.json"
                    draft = json.loads(load(draft_path)["choices"][0]["message"]["content"])
                    validate(draft, SCHEMA)
                    assert message["draft_to_check"] == draft
                    assert search["verification"]["query"] == entry["claim"]["text"] + " " + draft["rationale_short"]
            response_path = log_dir / f"{number:03d}-verify-response.json"
        else:
            request = request_rows[case_id]["request"]
            assert request["model"] == model
            assert json.loads(request["messages"][1]["content"]) == {
                "paper": article, "instance_id": case_id, "claim": entry["claim"]["text"]
            }
            response_path = log_dir / f"response-{number:03d}.json"
        choice = load(response_path)["choices"][0]
        try:
            if choice["finish_reason"] != "stop":
                raise ValueError(f"Finish reason: {choice['finish_reason']}")
            response = json.loads(choice["message"]["content"])
            validate(response, SCHEMA)
            if response["instance_id"] != case_id:
                raise ValueError("Wrong instance ID")
        except (ValidationError, ValueError, TypeError) as error:
            if agent:
                raise
            invalid_responses[case_id] = error.message if isinstance(error, ValidationError) else str(error)
            response = {"verdict": "invalid_response", "predicted_eids": []}
        unknown = set(response["predicted_eids"]) - blocks.keys()
        if unknown:
            invalid_citations[case_id] = sorted(unknown)
        observations[case_id] = response
    if output_path.exists():
        saved = indexed(output_path)
        if output_path.parent == SUBMISSION:
            saved = {key: value for key, value in saved.items() if key in inputs}
        assert observations == saved, f"Raw log and output differ: {output_path}"
        assert not invalid_citations, f"Unknown citations in accepted output: {output_path}"
    else:
        assert invalid_citations or invalid_responses, f"Missing accepted output: {output_path}"
    return observations, invalid_citations, invalid_responses


def score(predictions, references):
    assert predictions.keys() == references.keys()
    matches = 0
    for key, prediction in predictions.items():
        matches += len(set(prediction["predicted_eids"]) & set(references[key]["supporting_eids"]))
    return {
        "verdict_agreement": [sum(row["verdict"] == references[key]["verdict"]
                                  for key, row in predictions.items()), len(references)],
        "evidence_precision": [matches, sum(len(row["predicted_eids"]) for row in predictions.values())],
        "evidence_recall": [matches, sum(len(row["supporting_eids"]) for row in references.values())],
        "verdict_counts": dict(Counter(row["verdict"] for row in predictions.values())),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs-only", action="store_true")
    args = parser.parse_args()
    model, originals, variants = verify_inputs()
    if args.inputs_only:
        print("Verified frozen Qwen settings, both original articles, and 24 input variants.")
        return
    for inputs, logs, output, agent in (
        (originals, "baseline-local-02", SUBMISSION / "llm_raw.jsonl", False),
        (originals, "agent-local-01", SUBMISSION / "agent_raw.jsonl", True),
        (originals, "robustness-original-02", ROBUSTNESS / "original_agent_raw.jsonl", True),
        (variants, "robustness-agent-03", ROBUSTNESS / "agent_raw.jsonl", True),
    ):
        _, invalid_citations, invalid_responses = audit_run(inputs, model, logs, output, agent)
        assert not invalid_citations and not invalid_responses, logs
    print("Verified both articles' inputs and all retained Alfarra model logs.")


if __name__ == "__main__":
    main()
