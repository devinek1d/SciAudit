"""Reproduce the team tables from the saved model outputs and reference sets."""

from hashlib import sha256
import json
from pathlib import Path

from jsonschema import validate

from cub_paths import article_path
from run_cub_baseline import extract_json
from verify_evaluation import SCHEMA, indexed, load, score


ROOT = Path(__file__).resolve().parents[1]
SUBMISSION = ROOT / "data/submission"
CUB = ROOT / "data/robustness-cub"


def prediction(path):
    content = load(path)["choices"][0]["message"]["content"]
    row = json.loads(extract_json(content))
    validate(row, SCHEMA)
    return row


def check_predictions(rows, inputs, logs, *, agent):
    assert rows.keys() == inputs.keys()
    for key, row in rows.items():
        file = logs / f"{key}-verify-response.json" if agent else logs / f"{key}-response.json"
        retry = logs / f"{key}-response-2.json"
        if not agent and retry.is_file():
            file = retry
        assert row == prediction(file), f"Raw prediction differs from its log: {key}"
        paper = load(article_path(ROOT, inputs[key]["article_path"]))
        assert set(row["predicted_eids"]) <= {block["bid"] for block in paper["blocks"]}


def compare_stages(drafts, final, references):
    return {
        "draft": score(drafts, references),
        "final": score(final, references),
        "verdict_changes": sum(drafts[key]["verdict"] != row["verdict"]
                               for key, row in final.items()),
        "evidence_set_changes": sum(set(drafts[key]["predicted_eids"]) != set(row["predicted_eids"])
                                    for key, row in final.items()),
    }


def main():
    team_inputs = indexed(SUBMISSION / "inputs.jsonl")
    source_audit = indexed(ROOT / "data/review/source_audit.jsonl")
    assert len(team_inputs) == 12 and source_audit.keys() == team_inputs.keys()
    for key, entry in source_audit.items():
        article = load(article_path(ROOT, team_inputs[key]["article_path"]))
        assert set(entry["supporting_eids"]) <= {block["bid"] for block in article["blocks"]}
        assert (ROOT / entry["source_pdf"]).is_file()
        assert entry["review_kind"] == "assistant_source_audit"
    freeze = load(CUB / "freeze.json")
    for path, digest in freeze["sha256"].items():
        archived_path = "data/review/cub_author_labels.jsonl" if path == "data/submission/manual.jsonl" else path
        assert sha256(article_path(ROOT, archived_path).read_bytes()).hexdigest() == digest, path
    inputs = indexed(CUB / "original_inputs.jsonl")
    variants = indexed(CUB / "variant_inputs.jsonl")
    manifest = indexed(CUB / "manifest.jsonl", "variant_instance_id")
    assert len(inputs) == 6 and len(variants) == 12 and variants.keys() == manifest.keys()
    references = indexed(CUB / "preliminary_references.jsonl")
    # These are preliminary CUB author labels in the prediction format, not
    # signed human annotations. Keep the experiment check separate from manual.jsonl.
    author_labels = indexed(ROOT / "data/review/cub_author_labels.jsonl")
    for key, reference in references.items():
        assert reference["verdict"] == author_labels[key]["verdict"]
        assert reference["supporting_eids"] == author_labels[key]["predicted_eids"]
    for key, variant in variants.items():
        entry = manifest[key]
        original = inputs[entry["source_instance_id"]]
        assert variant["article_path"] == entry["article_path"]
        if entry["transformation"] == "article_format":
            before = load(article_path(ROOT, original["article_path"]))
            after = load(article_path(ROOT, variant["article_path"]))
            assert before != after and original["claim"] == variant["claim"]
            for first, second in zip(before["blocks"], after["blocks"], strict=True):
                if first["kind"] == "table":
                    assert first == second, key
                first["text"] = first["text"].split()
                second["text"] = second["text"].split()
            assert before == after, key
        else:
            assert entry["transformation"] == "claim_paraphrase"
            assert original["article_path"] == variant["article_path"]
            assert original["claim"]["text"] != variant["claim"]["text"]

    metrics = {}
    for method, file in (("baseline", "llm"), ("agent", "agent")):
        original = indexed(SUBMISSION / f"{file}_raw_cub.jsonl")
        modified = indexed(CUB / f"{method}_raw.jsonl")
        check_predictions(original, inputs, SUBMISSION / f"{file}_raw_cub", agent=method == "agent")
        check_predictions(modified, variants, CUB / f"{method}_raw", agent=method == "agent")
        stability = {}
        for kind in ("claim_paraphrase", "article_format"):
            paired = {entry["source_instance_id"]: modified[key] for key, entry in manifest.items()
                      if entry["transformation"] == kind}
            assert paired.keys() == original.keys()
            stability[kind] = {
                **score(paired, references),
                "unchanged_verdict": sum(row["verdict"] == original[key]["verdict"]
                                         for key, row in paired.items()),
                "same_evidence": sum(set(row["predicted_eids"]) == set(original[key]["predicted_eids"])
                                     for key, row in paired.items()),
            }
        metrics[method] = {"original": score(original, references), "robustness": stability}
    cub_final = indexed(SUBMISSION / "agent_raw_cub.jsonl")
    cub_drafts = {key: prediction(SUBMISSION / "agent_raw_cub" / f"{key}-draft-response.json")
                  for key in cub_final}
    qwen_final = {key: row for key, row in indexed(SUBMISSION / "agent_raw.jsonl").items()
                  if key.startswith("alfarra_")}
    qwen_drafts = {key: prediction(ROOT / "logs/agent-local-01" / f"{n:03d}-draft-response.json")
                   for n, key in enumerate(qwen_final, 1)}
    all_refs = indexed(ROOT / "data/robustness/preliminary_references.jsonl")
    result = {
        "cub": metrics,
        "verification_ablation": {
            "alfarra": compare_stages(qwen_drafts, qwen_final, {key: all_refs[key] for key in qwen_final}),
            "cub": compare_stages(cub_drafts, cub_final, references),
        },
    }
    (ROOT / "reports/team_metrics.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print("CUB freeze, source paths, raw responses, variant pairs and stage metrics verified.")


if __name__ == "__main__":
    main()
