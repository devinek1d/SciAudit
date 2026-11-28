"""Retrieve evidence, draft a verdict, and verify it against a second search."""

import argparse
from collections import Counter
import json
import math
from pathlib import Path
import re

from jsonschema import validate

from run import SCHEMA_PATH, SYSTEM, predict, prepare, write_jsonl


def tokens(text):
    return re.findall(r"[a-z]+|\d+(?:\.\d+)?", text.casefold())


class PaperSearch:
    def __init__(self, blocks):
        self.blocks = blocks
        self.terms = [Counter(tokens(block["text"])) for block in blocks]
        self.lengths = [sum(counts.values()) for counts in self.terms]
        self.average = sum(self.lengths) / len(blocks) or 1
        self.frequency = Counter(term for counts in self.terms for term in counts)

    def rank(self, query, limit, excluded=()):
        terms = sorted(set(tokens(query)) & self.frequency.keys())
        results = []
        for block, counts, length in zip(self.blocks, self.terms, self.lengths):
            if block["bid"] in excluded:
                continue
            normalization = 1.2 * (0.25 + 0.75 * length / self.average)
            score = sum(
                math.log1p((len(self.blocks) - self.frequency[term] + 0.5)
                           / (self.frequency[term] + 0.5))
                * (2.2 * counts[term]) / (counts[term] + normalization)
                for term in terms
            )
            results.append((score, block))
        results.sort(key=lambda result: -result[0])
        return [{"score": score, "block": block} for score, block in results[:limit] if score > 0]


def assess(args, stem, schema, instance_id, claim, results, draft=None):
    blocks = [result["block"] for result in results]
    ids = [block["bid"] for block in blocks]
    payload = {"instance_id": instance_id, "claim": claim, "retrieved_blocks": blocks}
    instruction = SYSTEM.replace("supplied full paper. Search the paper yourself.",
                                 "retrieved blocks from the paper.")
    if draft is not None:
        payload["draft_to_check"] = draft
        instruction = (
            "Independently verify the draft against the retrieved evidence. Recheck numbers, "
            "comparisons, and experimental scope. Change the verdict or citations if needed. "
            + instruction
        )
    properties = {
        **schema["properties"],
        "instance_id": {"const": instance_id},
        "predicted_eids": {
            **schema["properties"]["predicted_eids"], "maxItems": 4,
            "items": {"enum": ids} if ids else {"type": "string"},
        },
        "rationale_short": {**schema["properties"]["rationale_short"], "maxLength": 280},
    }
    if not ids:
        properties["predicted_eids"]["maxItems"] = 0
    request = {
        "model": args.model,
        "messages": [
            {"role": "system", "content": instruction + json.dumps(schema)},
            {"role": "user", "content": json.dumps(payload, ensure_ascii=False)},
        ],
        "response_format": {
            "type": "json_schema",
            "json_schema": {"name": "prediction", "strict": True,
                            "schema": {**schema, "properties": properties}},
        },
    }
    write_jsonl(args.logs / f"{stem}-request.jsonl", [request])
    content = predict(args.endpoint, request, None, args.logs / f"{stem}-response.json")
    result = json.loads(content)
    validate(result, {**schema, "properties": properties})
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--logs", type=Path, required=True)
    parser.add_argument("--model", default="qwen3.5-0.8b-q4-k-m")
    parser.add_argument("--endpoint", default="http://127.0.0.1:8791/v1/chat/completions")
    args = parser.parse_args()
    if args.output.exists():
        parser.error("The output already exists. Choose a new output path.")
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    inputs = prepare(args.input, args.model, schema)
    args.logs.mkdir(parents=True, exist_ok=False)
    indexes = {}
    predictions = []
    for index, (instance_id, request, _) in enumerate(inputs, 1):
        payload = json.loads(request["messages"][1]["content"])
        paper, claim = payload["paper"], payload["claim"]
        paper_version = json.dumps(paper, ensure_ascii=False)
        if paper_version not in indexes:
            indexes[paper_version] = PaperSearch(paper["blocks"])
        search = indexes[paper_version]
        primary = search.rank(claim, 10)
        draft = assess(args, f"{index:03d}-draft", schema, instance_id, claim, primary)
        query = f"{claim} {draft['rationale_short']}"
        extra = search.rank(query, 6, {row["block"]["bid"] for row in primary})
        write_jsonl(args.logs / f"{index:03d}-search.jsonl", [
            {"stage": stage, "query": text,
             "ranked": [{"bid": row["block"]["bid"], "score": row["score"]} for row in results]}
            for stage, text, results in (("draft", claim, primary), ("verification", query, extra))
        ])
        result = assess(args, f"{index:03d}-verify", schema, instance_id, claim, primary + extra, draft)
        predictions.append(result)
        print(f"Verified {index}/{len(inputs)}.", flush=True)
    write_jsonl(args.output, predictions)


if __name__ == "__main__":
    main()
