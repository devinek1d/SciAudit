"""Score recorded Qwen outputs against the participants' agreed labels."""

import argparse
import json
from pathlib import Path

from verify_evaluation import indexed, score


SUBMISSION = Path("data/submission")
OUTPUT = Path("reports/agreed_qwen_metrics.json")


def changes(raw, corrected):
    raw_ids, target_ids = raw["predicted_eids"], corrected["supporting_eids"]
    delta = set()
    if raw["verdict"] != corrected["verdict"]:
        delta.add(f'verdict: {raw["verdict"]} -> {corrected["verdict"]}')
    delta.update(f"supporting_eids: remove {bid}" for bid in set(raw_ids) - set(target_ids))
    delta.update(f"supporting_eids: add {bid}" for bid in set(target_ids) - set(raw_ids))
    return delta


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Compare with committed metrics.")
    args = parser.parse_args()
    agreed = indexed(SUBMISSION / "final_annotations.jsonl")
    reviews = indexed(SUBMISSION / "reviews.jsonl")
    manual = indexed(SUBMISSION / "manual.jsonl")
    assert agreed.keys() == reviews.keys() == manual.keys()
    verified = {row["source_instance_id"]: row for row in indexed(
        "data/review/paraphrase_reviews.jsonl", "variant_instance_id").values() if row["equivalent"]}
    assert len(verified) >= 8 and verified.keys() <= agreed.keys()
    for key, row in verified.items():
        assert row["variant_instance_id"] == f"{key}_paraphrase" and row["reviewer_id"] == reviews[key]["reviewer_id"], key
    for key, row in agreed.items():
        review = reviews[key]
        assert row["reviewer_id"] == review["reviewer_id"] != review["author_id"] == row["annotator_id"] == manual[key]["annotator_id"], key
        assert review["source_checked"] and row["review_status"] in {"agreed", "resolved"}, key
    result = {"model": "qwen3.5-0.8b-q4-k-m", "articles": {}}
    for paper, originals_dir, variants_file in [
        ("alfarra", "data/robustness/original_agent_raw.jsonl", "data/robustness/agent_raw.jsonl"),
        ("cub", "data/robustness-cub/qwen_original_agent.jsonl", "data/robustness-cub/qwen_variant_agent.jsonl"),
    ]:
        references = {key: row for key, row in agreed.items() if key.startswith(paper + "_")}
        assert len(references) == 6
        article = result["articles"][paper] = {"methods": {}, "robustness": {}}
        for label, method in [("baseline", "llm"), ("agent", "agent")]:
            raw = indexed(SUBMISSION / f"{method}_raw.jsonl")
            corrected = indexed(SUBMISSION / f"{method}_corrected.jsonl")
            assert raw.keys() == corrected.keys() == agreed.keys()
            predictions = {key: raw[key] for key in references}
            for key, prediction in predictions.items():
                assert changes(prediction, corrected[key]) == set(corrected[key]["changes_from_raw"]), key
            article["methods"][label] = {
                **score(predictions, references),
                "verdict_corrections": sum(raw[key]["verdict"] != corrected[key]["verdict"] for key in references),
                "evidence_corrections": sum(set(raw[key]["predicted_eids"]) != set(corrected[key]["supporting_eids"]) for key in references),
                "draft_corrections": sum(corrected[key]["review_status"] == "draft" for key in references),
            }
        originals, variants = indexed(originals_dir), indexed(variants_file)
        for suffix in ("paraphrase", "format"):
            predictions = {f"{key}_{suffix}": variants[f"{key}_{suffix}"] for key in references}
            verified_keys = references.keys() & verified.keys()
            same_verdict = {key for key in references if originals[key]["verdict"] == variants[f"{key}_{suffix}"]["verdict"]}
            same_evidence = {key for key in references if set(originals[key]["predicted_eids"]) == set(variants[f"{key}_{suffix}"]["predicted_eids"])}
            article["robustness"][suffix] = {
                **score(predictions, {key: references[key.removesuffix(f"_{suffix}")] for key in predictions}),
                "verdict_stable": len(same_verdict),
                "evidence_stable": len(same_evidence),
                "verified_subset": {
                    "total": len(verified_keys),
                    "verdict_stable": len(same_verdict & verified_keys),
                    "evidence_stable": len(same_evidence & verified_keys),
                },
            }
    if args.check:
        assert json.loads(OUTPUT.read_bytes()) == result, "Committed agreed metrics differ from the Qwen outputs."
    else:
        OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")
    print("Verified agreed labels, all 24 correction deltas, and Qwen scores.")


if __name__ == "__main__":
    main()
