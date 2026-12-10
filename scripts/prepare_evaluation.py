"""Freeze the ResNet holdout and construct the eight paired robustness cases."""

from hashlib import sha256
import json
from pathlib import Path


SUBMISSION = Path("data/submission")
HOLDOUT = Path("data/holdout")
ROBUSTNESS = Path("data/robustness")
PARAPHRASES = {
    "alfarra_01": "When episodic ImageNet-C evaluation runs online, the faster SHOT method has a lower mean error rate than SAR.",
    "alfarra_02": "AdaBN and SAR achieve mean error rates of 68.5% and 56.2%, respectively, in the offline episodic ImageNet-C evaluation.",
    "alfarra_03": "At inference time, test-time adaptation can update a pretrained model using unlabeled test inputs and a proxy objective.",
    "alfarra_04": "Extra computations for test-time adaptation can make a method process inputs more slowly relative to the rate at which they arrive.",
    "alfarra_05": "The proposed online protocol gives slower methods fewer batches to adapt on, but the model still predicts on the batches skipped for adaptation.",
    "alfarra_06": "Across all tested stream speeds in the episodic ImageNet-C experiment, EATA records the smallest mean error of the five methods.",
    "resnet_03": "For the plain networks evaluated on ImageNet, validation error is higher at 34 layers than at 18 layers.",
    "resnet_05": "The 152-layer ResNet requires 11.3 billion FLOPs, compared with 15.3 billion for VGG-16 and 19.6 billion for VGG-19.",
}
DEVELOPMENT_EVIDENCE = [
    ("p05-b001-table", "p07-b002"),
    ("p01-b027", "p05-b001-table"),
    ("p01-b029", "p05-b013"),
    ("p04-b014", "p04-b009-table"),
    ("p03-b007", "p04-b007", "p04-b008", "p04-b012"),
    ("p07-b016", "p08-b007"),
]
HOLDOUT_EVIDENCE = [
    ("b014",),
    ("S3.SS1.p2.1",),
    ("S4.T2.3", "S4.SS1.p3.1"),
    ("S4.T3.3", "S4.SS1.p10.1"),
    ("S4.SS1.p14.1",),
    ("b084", "S4.T6.3.1", "S4.SS2.p5.1"),
]


def records(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def jsonl(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")


def references(inputs, evidence):
    for row, ids in zip(inputs, evidence, strict=True):
        blocks = json.loads(Path(row["article_path"]).read_text(encoding="utf-8"))["blocks"]
        if not set(ids) <= {block["bid"] for block in blocks}:
            raise ValueError(f"Unknown reference block for {row['instance_id']}")
        yield {"instance_id": row["instance_id"], "verdict": "warranted", "supporting_eids": ids}


def main():
    development = [row for row in records(SUBMISSION / "inputs.jsonl")
                   if row["paper_id"] == "pmlr-v235-alfarra24a"]
    holdout = records(Path("archive/resnet/inputs.jsonl"))
    jsonl(HOLDOUT / "inputs.jsonl", holdout)
    jsonl(HOLDOUT / "preliminary_references.jsonl", references(holdout, HOLDOUT_EVIDENCE))
    selected = [row for row in development + holdout if row["instance_id"] in PARAPHRASES]
    jsonl(ROBUSTNESS / "original_inputs.jsonl", selected)
    reference_set = {
        row["instance_id"]: row
        for row in [*references(development, DEVELOPMENT_EVIDENCE), *references(holdout, HOLDOUT_EVIDENCE)]
    }
    jsonl(ROBUSTNESS / "preliminary_references.jsonl",
          [reference_set[row["instance_id"]] for row in selected])

    variants = []
    manifest = []
    formatted = {}
    for row in selected:
        original_path = row["article_path"]
        if original_path not in formatted:
            article = json.loads(Path(original_path).read_text(encoding="utf-8"))
            for block in article["blocks"]:
                # Keep table alignment intact while varying whitespace in prose.
                if block["kind"] in {"text", "caption", "heading"}:
                    block["text"] = "\n".join("  ".join(line.split())
                                              for line in block["text"].splitlines())
            variant_path = ROBUSTNESS / "papers" / Path(original_path).name
            variant_path.parent.mkdir(parents=True, exist_ok=True)
            variant_path.write_text(json.dumps(article, ensure_ascii=False, indent=2) + "\n",
                                    encoding="utf-8")
            formatted[original_path] = variant_path.as_posix()
        source_id = row["instance_id"]
        paraphrase = {**row, "instance_id": f"{source_id}_paraphrase",
                      "claim": {**row["claim"], "text": PARAPHRASES[source_id]}}
        reformatted = {**row, "instance_id": f"{source_id}_format",
                       "article_path": formatted[original_path]}
        variants.extend([paraphrase, reformatted])
        for transformation, variant in (("claim_paraphrase", paraphrase), ("article_format", reformatted)):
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
        "model": "qwen3.5-0.8b-q4-k-m",
        "runtime": "llama.cpp b12722",
        "weights_sha256": "34c03032b8697e0f2be00a51fc87309cddf284ed03b670ef51b656f0560b291f",
        "settings": {"context": 65536, "parallel": 1, "reasoning": "off",
                     "temperature": 0, "seed": 42, "max_generation_tokens": 768},
        "sha256": {
            path: sha256(Path("baseline_frozen.py" if path == "run.py" else path).read_bytes()).hexdigest() for path in (
                "run.py", "run_agent.py", "schemas/prediction.schema.json",
                "data/holdout/inputs.jsonl", "data/holdout/preliminary_references.jsonl",
                "data/robustness/original_inputs.jsonl", "data/robustness/variant_inputs.jsonl",
                "data/robustness/manifest.jsonl", "data/robustness/preliminary_references.jsonl",
                *formatted.keys(), *formatted.values(),
            )
        },
    }
    (HOLDOUT / "freeze.json").write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
