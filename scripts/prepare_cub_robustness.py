"""Build the robustness set for the CUB paper: paraphrased claims + reformatted article.

Follows the pattern of prepare_evaluation.py but keeps CUB variants in a
separate data/robustness-cub/ directory so the frozen alfarra/resnet evaluation
(data/holdout/freeze.json) stays untouched.
"""

from hashlib import sha256
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SUBMISSION = ROOT / "data/submission"
ROBUSTNESS = ROOT / "data/robustness-cub"
PAPER_ID = "arxiv-2505.16518v3"

PARAPHRASES = {
    "cub_01": "In CUB's DRUID test split there are 4,302 examples: 43.5% come with gold contexts, 56.1% with conflicting contexts, and only 0.4% with irrelevant contexts.",
    "cub_02": "When assessed without context on CUB CounterFact samples, Pythia 6.9B attains the greatest memorisation rate of all CUB models (99.6%), whereas GPT-2 XL attains the smallest (71.8%).",
    "cub_03": "The Pareto frontier analysis on CounterFact assigns the LM-CMT pair (Qwen 32B Instruct, Multi-agent) a robustness score of 100.0 together with a faithfulness score of 60.32.",
    "cub_04": "Instruction tuning is associated with better performance on conflicting and irrelevant DRUID contexts, with correlations reaching as high as rho = 0.77 (PH3 +memory on conflicting DRUID contexts).",
    "cub_05": "For CounterFact, Regular (no CMT) models generally perform worse across all context types as the model size grows.",
    "cub_06": "In total, all CMT experiments in CUB consumed roughly 900 GPU hours, while the API-based experiments cost roughly 120 USD for Cohere Command A and roughly 110 USD for OpenAI GPT-4.1/GPT-4.1 mini.",
}


def records(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def jsonl(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows),
                     encoding="utf-8")


def main():
    manual = {row["instance_id"]: row for row in records(ROOT / "data/review/cub_author_labels.jsonl")}
    selected = [row for row in records(SUBMISSION / "inputs.jsonl") if row["paper_id"] == PAPER_ID]
    assert len(selected) == 6, f"expected 6 CUB claims, got {len(selected)}"

    jsonl(ROBUSTNESS / "original_inputs.jsonl", selected)
    jsonl(ROBUSTNESS / "preliminary_references.jsonl", [
        {"instance_id": row["instance_id"], "verdict": "warranted",
         "supporting_eids": manual[row["instance_id"]]["predicted_eids"]}
        for row in selected
    ])

    article_path = selected[0]["article_path"]
    article = json.loads((ROOT / article_path).read_text(encoding="utf-8"))
    for block in article["blocks"]:
        if block["kind"] in {"text", "caption", "heading"}:
            block["text"] = "\n".join("  ".join(line.split())
                                      for line in block["text"].splitlines())
    variant_path = ROBUSTNESS / "papers" / Path(article_path).name
    variant_path.parent.mkdir(parents=True, exist_ok=True)
    variant_path.write_text(json.dumps(article, ensure_ascii=False, indent=2) + "\n",
                            encoding="utf-8")

    variants = []
    manifest = []
    for row in selected:
        source_id = row["instance_id"]
        paraphrase = {**row, "instance_id": f"{source_id}_paraphrase",
                      "claim": {**row["claim"], "text": PARAPHRASES[source_id]}}
        reformatted = {**row, "instance_id": f"{source_id}_format",
                       "article_path": variant_path.as_posix()}
        variants.extend([paraphrase, reformatted])
        for transformation, variant in (("claim_paraphrase", paraphrase),
                                        ("article_format", reformatted)):
            manifest.append({
                "source_instance_id": source_id,
                "variant_instance_id": variant["instance_id"],
                "transformation": transformation,
                "article_path": variant["article_path"],
                "semantic_equivalence_checked": False,
            })
    jsonl(ROBUSTNESS / "variant_inputs.jsonl", variants)
    jsonl(ROBUSTNESS / "manifest.jsonl", manifest)

    freeze = {
        "paper": PAPER_ID,
        "sha256": {
            path: sha256(Path(path).read_bytes()).hexdigest() for path in (
                "schemas/prediction.schema.json",
                "data/submission/inputs.jsonl",
                "data/review/cub_author_labels.jsonl",
                "data/robustness-cub/original_inputs.jsonl",
                "data/robustness-cub/variant_inputs.jsonl",
                "data/robustness-cub/manifest.jsonl",
                "data/robustness-cub/preliminary_references.jsonl",
                article_path, variant_path.as_posix(),
            )
        },
    }
    (ROBUSTNESS / "freeze.json").write_text(json.dumps(freeze, indent=2) + "\n",
                                            encoding="utf-8")
    print(f"robustness-cub: 6 original + {len(variants)} variants, manifest {len(manifest)}")


if __name__ == "__main__":
    main()
