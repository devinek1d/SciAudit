"""Audit frozen Qwen CUB runs and write reproducible JSON metrics."""

import argparse
import hashlib
import json
from pathlib import Path

from jsonschema import validate, ValidationError

from verify_evaluation import audit_run


ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data/robustness-cub"
LOGS = ROOT / "logs"
OUTPUT = ROOT / "reports/cub_qwen_metrics.json"
SCHEMA = json.loads((ROOT / "schemas/prediction.schema.json").read_text(encoding="utf-8"))

RUNS = {
    "baseline_original": (DATA / "qwen_original_baseline.jsonl", LOGS / "cub-qwen-original-baseline", DATA / "original_inputs.jsonl", "baseline"),
    "agent_original": (DATA / "qwen_original_agent.jsonl", LOGS / "cub-qwen-original-agent", DATA / "original_inputs.jsonl", "agent"),
    "agent_variants": (DATA / "qwen_variant_agent.jsonl", LOGS / "cub-qwen-variant-agent", DATA / "qwen_variant_inputs.jsonl", "agent"),
}


def rows(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def metric(predictions, gold):
    matches = sum(p["verdict"] == gold[p["instance_id"]]["verdict"] for p in predictions)
    cited = sum(len(p["predicted_eids"]) for p in predictions)
    hits = sum(len(set(p["predicted_eids"]) & set(gold[p["instance_id"]]["supporting_eids"])) for p in predictions)
    ref_total = sum(len(gold[p["instance_id"]]["supporting_eids"]) for p in predictions)
    return {
        "n": len(predictions), "verdict_matches": matches,
        "verdict_agreement": matches / len(predictions) if predictions else None,
        "evidence_hits": hits, "evidence_citations": cited,
        "evidence_reference_total": ref_total,
        "evidence_precision": hits / cited if cited else None,
        "evidence_recall": hits / ref_total if ref_total else None,
    }


def response(path):
    obj = json.loads(path.read_text(encoding="utf-8"))
    content = obj["choices"][0]["message"]["content"]
    return obj, json.loads(content)


def timing(path):
    obj, _ = response(path)
    t = obj.get("timings", {})
    return {
        "prompt_ms": t.get("prompt_ms"),
        "generation_ms": t.get("predicted_ms"),
        "total_ms": (t["prompt_ms"] + t["predicted_ms"] if "prompt_ms" in t and "predicted_ms" in t else None),
        "prompt_tokens": obj.get("usage", {}).get("prompt_tokens"),
        "completion_tokens": obj.get("usage", {}).get("completion_tokens"),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--require-complete", action="store_true")
    args = parser.parse_args()
    freeze = json.loads((ROOT / "data/holdout/freeze.json").read_text(encoding="utf-8"))
    frozen_checks = {}
    for name, expected in freeze["sha256"].items():
        path = ROOT / name
        actual = digest(path)
        frozen_checks[name] = {"expected": expected, "actual": actual, "match": actual == expected}
    if not all(item["match"] for item in frozen_checks.values()):
        raise ValueError("Frozen files failed hash verification.")
    references = {r["instance_id"]: r for r in rows(ROOT / "data/submission/final_annotations.jsonl")
                  if r["instance_id"].startswith("cub_")}
    result = {
        "model": freeze["model"], "runtime": freeze["runtime"], "settings": freeze["settings"],
        "weights_sha256": freeze["weights_sha256"],
        "frozen_file_checks": frozen_checks,
        "reference_status": "Agreed CUB labels. See data/review/paraphrase_reviews.jsonl for confirmed paraphrases.",
        "runs": {},
    }
    originals = {}
    for label, (output, logs, input_path, method) in RUNS.items():
        if not output.exists():
            result["runs"][label] = {"status": "pending", "output": output.relative_to(ROOT).as_posix()}
            continue
        inputs = rows(input_path)
        expected = {r["instance_id"]: r for r in inputs}
        predictions = rows(output)
        audit_run(expected, freeze["model"], logs, output, method == "agent")
        issues = []
        seen = set()
        details = []
        timing_rows = []
        for index, prediction in enumerate(predictions, 1):
            iid = prediction.get("instance_id")
            if iid in seen:
                issues.append(f"duplicate instance_id: {iid}")
            seen.add(iid)
            if iid not in expected:
                issues.append(f"unexpected instance_id: {iid}")
                continue
            try:
                validate(prediction, SCHEMA)
            except ValidationError as error:
                issues.append(f"{iid}: schema: {error.message}")
            article = ROOT / expected[iid]["article_path"]
            valid_ids = {b["bid"] for b in json.loads(article.read_text(encoding="utf-8"))["blocks"]}
            unknown = sorted(set(prediction["predicted_eids"]) - valid_ids)
            if unknown:
                issues.append(f"{iid}: unknown evidence IDs: {unknown}")
            source = iid.removesuffix("_paraphrase").removesuffix("_format")
            item = {**prediction, "source_instance_id": source, "reference": references[source]}
            if method == "baseline":
                response_path = logs / f"response-{index:03d}.json"
                if response_path.exists():
                    raw, _ = response(response_path)
                    assert raw["model"] == freeze["model"], response_path
                    item["timing"] = timing(response_path)
                    timing_rows.append(item["timing"])
                else:
                    issues.append(f"{iid}: missing response log {response_path.name}")
            else:
                stage = {}
                for kind in ("draft", "verify"):
                    response_path = logs / f"{index:03d}-{kind}-response.json"
                    if response_path.exists():
                        raw, stage_prediction = response(response_path)
                        assert raw["model"] == freeze["model"], response_path
                        stage[kind] = {"prediction": stage_prediction, "timing": timing(response_path)}
                        timing_rows.append(stage[kind]["timing"])
                    else:
                        issues.append(f"{iid}: missing response log {response_path.name}")
                if "draft" in stage and "verify" in stage:
                    draft = stage["draft"]["prediction"]
                    final = stage["verify"]["prediction"]
                    item["stage_comparison"] = {
                        "draft": draft,
                        "draft_timing": stage["draft"]["timing"],
                        "verify_timing": stage["verify"]["timing"],
                        "verdict_changed": draft["verdict"] != final["verdict"],
                        "evidence_set_changed": set(draft["predicted_eids"]) != set(final["predicted_eids"]),
                        "rationale_exactly_same": draft["rationale_short"] == final["rationale_short"],
                    }
            details.append(item)
        missing = sorted(set(expected) - seen)
        if missing:
            issues.append(f"missing predictions: {missing}")
        gold = {p["instance_id"]: references[p["source_instance_id"]] for p in details}
        scored = metric(details, gold)
        grouped = {}
        if "variants" in label:
            for kind in ("paraphrase", "format"):
                group = [p for p in details if p["instance_id"].endswith("_" + kind)]
                grouped[kind] = metric(group, gold)
                base = originals.get(method, {})
                grouped[kind]["verdict_stable_vs_original"] = sum(p["verdict"] == base[p["source_instance_id"]]["verdict"] for p in group if p["source_instance_id"] in base)
                grouped[kind]["evidence_set_stable_vs_original"] = sum(set(p["predicted_eids"]) == set(base[p["source_instance_id"]]["predicted_eids"]) for p in group if p["source_instance_id"] in base)
                grouped[kind]["rationale_exactly_same_vs_original"] = sum(
                    p["rationale_short"] == base[p["source_instance_id"]]["rationale_short"]
                    for p in group if p["source_instance_id"] in base)
        else:
            originals[method] = {p["instance_id"]: p for p in details}
        valid_times = [t["total_ms"] for t in timing_rows if t["total_ms"] is not None]
        result["runs"][label] = {
            "status": "complete" if not issues else "invalid_or_incomplete",
            "output": output.relative_to(ROOT).as_posix(), "input": input_path.relative_to(ROOT).as_posix(),
            "logs": logs.relative_to(ROOT).as_posix(), "method": method,
            "issues": issues, "metrics": scored, "variant_groups": grouped,
            "timing": {"response_count": len(valid_times), "total_ms": sum(valid_times),
                       "mean_response_ms": sum(valid_times) / len(valid_times) if valid_times else None},
            "stage_counts": {
                "verdict_changed": sum(p.get("stage_comparison", {}).get("verdict_changed", False) for p in details),
                "evidence_set_changed": sum(p.get("stage_comparison", {}).get("evidence_set_changed", False) for p in details),
                "rationale_exactly_same": sum(p.get("stage_comparison", {}).get("rationale_exactly_same", False) for p in details),
            } if method == "agent" else None,
            "predictions": details,
        }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(OUTPUT)
    for label, item in result["runs"].items():
        print(label, item["status"], item.get("metrics", {}))
    if args.require_complete and any(item["status"] != "complete" for item in result["runs"].values()):
        raise SystemExit("The required CUB runs are incomplete.")
    if args.require_complete:
        for label, name in [("baseline_original", "llm_raw.jsonl"), ("agent_original", "agent_raw.jsonl")]:
            path = ROOT / "data/submission" / name
            canonical_cub = [p for p in rows(path) if p["instance_id"].startswith("cub_")]
            assert canonical_cub == rows(RUNS[label][0]), path


if __name__ == "__main__":
    main()
