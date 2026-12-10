"""Score saved Qwen predictions against team-agreed labels. No model calls."""

import json
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def rows(relative):
    return [json.loads(line) for line in (DATA / relative).read_text(encoding="utf-8").splitlines() if line.strip()]


def by_id(relative):
    items = rows(relative)
    result = {x["instance_id"]: x for x in items}
    assert len(items) == len(result), relative
    return result


def compare(predictions, gold):
    refs = [(set(pred["predicted_eids"]), set(gold[key]["supporting_eids"])) for key, pred in predictions.items()]
    hits = sum(len(pred & expected) for pred, expected in refs)
    return {
        "verdict": [sum(pred["verdict"] == gold[key]["verdict"] for key, pred in predictions.items()), len(refs)],
        "precision": [hits, sum(len(pred) for pred, _ in refs)],
        "recall": [hits, sum(len(expected) for _, expected in refs)],
    }


def main():
    gold = by_id("submission/final_annotations.jsonl")
    assert set(gold) == set(by_id("submission/inputs.jsonl"))
    comparisons = {}
    for method in ("llm", "agent"):
        predictions = by_id(f"submission/{method}_raw.jsonl")
        assert predictions.keys() == gold.keys()
        for article in ("alfarra", "cub"):
            comparisons[f"{article}_{method}"] = compare(
                {k: v for k, v in predictions.items() if k.startswith(article + "_")}, gold
            )

    approved = rows("review/paraphrase_reviews.jsonl")
    assert len({r["source_instance_id"] for r in approved}) == len(approved) >= 8
    counts = {}
    for article in ("alfarra", "cub"):
        cub = article == "cub"
        directory = "robustness-cub" if cub else "robustness"
        original = by_id(directory + ("/qwen_original_agent.jsonl" if cub else "/original_agent_raw.jsonl"))
        variants = by_id(directory + ("/qwen_variant_agent.jsonl" if cub else "/agent_raw.jsonl"))
        manifest = {(r["source_instance_id"], r["transformation"]): r["variant_instance_id"]
                    for r in rows(directory + "/manifest.jsonl")}
        chosen = [r for r in approved if r["source_instance_id"].startswith(article + "_")]
        for entry in chosen:
            source = entry["source_instance_id"]
            variant_id = entry["variant_instance_id"]
            assert entry["equivalent"] and entry["reviewer_id"] == gold[source]["reviewer_id"]
            assert manifest[(source, "claim_paraphrase")] == variant_id
            variant = by_id(entry["variant_input"].removeprefix("data/"))[variant_id]
            assert sha256(variant["claim"]["text"].encode()).hexdigest() == entry["text_sha256"]
        for transform in ("claim_paraphrase", "article_format"):
            pairs = [(r["source_instance_id"], original[r["source_instance_id"]],
                      variants[manifest[(r["source_instance_id"], transform)]]) for r in chosen]
            counts[f"{article}_{transform}"] = {
                "n": len(pairs),
                "unchanged_verdict": sum(before["verdict"] == after["verdict"] for _, before, after in pairs),
                "unchanged_evidence": sum(set(before["predicted_eids"]) == set(after["predicted_eids"])
                                          for _, before, after in pairs),
                "accuracy_before": sum(before["verdict"] == gold[key]["verdict"] for key, before, _ in pairs),
                "accuracy_after": sum(after["verdict"] == gold[key]["verdict"] for key, _, after in pairs),
            }
    print(json.dumps({"originals": comparisons, "human_checked_stability": counts}, indent=2))


if __name__ == "__main__":
    main()
