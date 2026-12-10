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


def verify_inputs():
    freeze = load(HOLDOUT / "freeze.json")
    for filename, digest in freeze["sha256"].items():
        frozen_file = Path("baseline_frozen.py" if filename == "run.py" else filename)
        assert sha256(frozen_file.read_bytes()).hexdigest() == digest, f"Changed file: {frozen_file}"
    earlier = load(HOLDOUT / "freeze-before-cache-fix.json")
    assert all(earlier[key] == freeze[key] for key in ("model", "runtime", "weights_sha256", "settings"))
    changed = {path for path, digest in earlier["sha256"].items() if freeze["sha256"][path] != digest}
    assert changed == {"run_agent.py", *(path for path in changed if path.startswith("data/robustness/papers/"))}
    originals = indexed(ROBUSTNESS / "original_inputs.jsonl")
    cases = indexed(ROBUSTNESS / "variant_inputs.jsonl")
    manifest = indexed(ROBUSTNESS / "manifest.jsonl", "variant_instance_id")
    assert len(originals) == 8 and len(cases) == 16 and cases.keys() == manifest.keys()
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
    assert len(by_original) == 16 and all(count == 1 for count in by_original.values())
    dev = indexed(SUBMISSION / "inputs.jsonl")
    holdout = indexed(HOLDOUT / "inputs.jsonl")
    input_schema = load("schemas/claim_input.schema.json")
    paper_schema = load("schemas/paper.schema.json")
    paper_paths = set()
    for row in [*dev.values(), *holdout.values(), *originals.values(), *cases.values()]:
        validate(row, input_schema)
        path = row["article_path"]
        if path not in paper_paths:
            article = load(path)
            validate(article, paper_schema)
            assert row["paper_id"] == article["paper_id"]
            assert len({block["bid"] for block in article["blocks"]}) == len(article["blocks"])
            paper_paths.add(path)
    dev_ids = {row["paper_id"] for row in dev.values()}
    holdout_ids = {row["paper_id"] for row in holdout.values()}
    assert len(holdout_ids) == 1 and not dev_ids & holdout_ids
    assert all(originals[key] == (dev | holdout)[key] for key in originals)
    return freeze, originals, cases, manifest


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


def model_seconds(log_dir, pattern):
    elapsed = 0
    for path in (LOGS / log_dir).glob(pattern):
        timing = load(path)["timings"]
        elapsed += timing["prompt_ms"] + timing["predicted_ms"]
    return round(elapsed / 1000, 2)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs-only", action="store_true")
    args = parser.parse_args()
    freeze, originals, variants, manifest = verify_inputs()
    if args.inputs_only:
        print("Verified frozen inputs, 8 originals, 16 variants, and both format-only papers.")
        return

    holdout = indexed(HOLDOUT / "inputs.jsonl")
    all_inputs = indexed(SUBMISSION / "inputs.jsonl")
    development = {
        case_id: row for case_id, row in all_inputs.items()
        if row["paper_id"] == "pmlr-v235-alfarra24a"
    }
    model = freeze["model"]
    baseline, baseline_invalid, baseline_malformed = audit_run(
        holdout, model, "holdout-baseline-01", HOLDOUT / "llm_raw.jsonl", False
    )
    development_baseline, _, _ = audit_run(
        development, model, "baseline-local-02", SUBMISSION / "llm_raw.jsonl", False
    )
    agent, agent_invalid, _ = audit_run(holdout, model, "holdout-agent-01", HOLDOUT / "agent_raw.jsonl", True)
    development_agent, dev_invalid, _ = audit_run(
        development, model, "agent-local-01", SUBMISSION / "agent_raw.jsonl", True
    )
    modified, variant_invalid, _ = audit_run(
        variants, model, "robustness-agent-03", ROBUSTNESS / "agent_raw.jsonl", True
    )
    original_predictions, original_invalid, _ = audit_run(
        originals, model, "robustness-original-02", ROBUSTNESS / "original_agent_raw.jsonl", True
    )
    assert not (agent_invalid or dev_invalid or variant_invalid or original_invalid)
    references = indexed(HOLDOUT / "preliminary_references.jsonl")
    paired_references = indexed(ROBUSTNESS / "preliminary_references.jsonl")
    dev_references = {key: paired_references[key] for key in development}
    result = {
        "reference_status": "preliminary",
        "development": {"baseline": score(development_baseline, dev_references),
                        "agent": score(development_agent, dev_references)},
        "holdout": {"baseline": score(baseline, references), "agent": score(agent, references),
                    "baseline_unknown_citations": baseline_invalid,
                    "baseline_invalid_responses": baseline_malformed,
                    "model_seconds": {
                        "baseline": model_seconds("holdout-baseline-01", "response-*.json"),
                        "agent": model_seconds("holdout-agent-01", "*-response.json"),
                    }},
        "robustness": {"original": score(original_predictions, paired_references)},
    }
    for transformation in ("claim_paraphrase", "article_format"):
        pairs = {
            entry["source_instance_id"]: modified[variant_id]
            for variant_id, entry in manifest.items() if entry["transformation"] == transformation
        }
        result["robustness"][transformation] = {
            **score(pairs, paired_references),
            "unchanged_verdict": [sum(row["verdict"] == original_predictions[key]["verdict"]
                                      for key, row in pairs.items()), len(pairs)],
            "exact_evidence_set": [
                sum(set(row["predicted_eids"]) == set(original_predictions[key]["predicted_eids"])
                    for key, row in pairs.items()), len(pairs)
            ],
            "cases": {
                key: {"original": original_predictions[key], "variant": row} for key, row in pairs.items()
            },
        }
    output = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    Path("reports/evaluation_results.json").write_text(output, encoding="utf-8")
    print("Verified full-paper requests, all response logs, and output files.")


if __name__ == "__main__":
    main()
