"""Convert the official PMLR alfarra24a PDF into SciAudit article blocks."""

import argparse
import json
from pathlib import Path
import re

import pymupdf


PAPER_ID = "pmlr-v235-alfarra24a"
TITLE = "Evaluation of Test-Time Adaptation Under Computational Time Constraints"
SOURCE = {
    "url": "https://proceedings.mlr.press/v235/alfarra24a.html",
    "authors": [
        "Motasem Alfarra", "Hani Itani", "Alejandro Pardo", "Shyma Yaser Alhuwaider",
        "Merey Ramazanova", "Juan Camilo Perez", "Zhipeng Cai", "Matthias Müller",
        "Bernard Ghanem",
    ],
    "year": 2024,
}
CAPTION = re.compile(r"^(Table|Figure) \d+:")
HEADING = re.compile(
    r"^(Abstract|Acknowledgements|References|[1-5]\. (?:Introduction|Related Work|"
    r"Methodology|Experiments|Conclusions)|[1-5]\.\d+\. .+|[A-D]\. (?:Methodology|"
    r"Experiments|Single Model Evaluation Scheme|Results on ResNet18)|[A-D]\.\d+\. .+)$"
)


def extract(pdf):
    blocks = []
    section = "Front matter"
    with pymupdf.open(pdf) as document:
        if len(document) != 16 or not document[0].get_text().startswith(TITLE):
            raise ValueError("Expected the 16-page official PMLR alfarra24a PDF.")
        for page_number, page in enumerate(document, 1):
            tables = sorted(page.find_tables().tables, key=lambda table: (table.bbox[1], table.bbox[0]))
            regions = [pymupdf.Rect(table.bbox) + (-2, -2, 2, 2) for table in tables]
            table_index = 0
            for raw in page.get_text("blocks"):
                x0, y0, x1, y1, original, _, block_type = raw
                if block_type != 0:
                    continue
                if any(region.contains(pymupdf.Point((x0 + x1) / 2, (y0 + y1) / 2)) for region in regions):
                    continue
                text = " ".join(re.sub(r"(?<=\w)-\n(?=[a-z])", "", original).split())
                if not text or (y0 > 725 and text == str(page_number)):
                    continue
                if page_number > 1 and y0 < 60 and text == TITLE:
                    continue
                caption = CAPTION.match(text)
                kind = "caption" if caption else "text"
                if HEADING.fullmatch(text):
                    section, kind = text, "heading"
                block = {
                    "bid": f"p{page_number:02d}-b{raw[5]:03d}",
                    "kind": kind, "text": text, "section": section, "page": page_number,
                }
                if caption:
                    block["label"] = caption.group()[:-1]
                blocks.append(block)
                if caption and caption.group(1) == "Table":
                    region = regions[table_index]
                    table_index += 1
                    table_text = page.get_text(clip=region, sort=True).strip("\n")
                    blocks.append({
                        **block, "bid": f"{block['bid']}-table", "kind": "table",
                        "text": f"{block['label']}\n{table_text}",
                    })
            if table_index != len(regions):
                raise ValueError(f"Table detection and captions disagree on PDF page {page_number}.")
    return blocks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--data", type=Path, default=Path("data"))
    args = parser.parse_args()
    blocks = extract(args.pdf)
    article = {"paper_id": PAPER_ID, "title": TITLE, "source": SOURCE, "blocks": blocks}
    article_path = args.data / "papers" / f"{PAPER_ID}.json"
    sources_path = args.data / "submission" / "paper_sources.jsonl"
    sources = []
    if sources_path.exists():
        sources = [json.loads(line) for line in sources_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    sources = [source for source in sources if source["paper_id"] != PAPER_ID]
    sources.append({
        "paper_id": PAPER_ID, "title": TITLE, "source": SOURCE["url"],
        "authors": SOURCE["authors"], "year": SOURCE["year"],
        "version": "ICML 2024, PMLR volume 235, proceedings version",
        "locations": {
            block["bid"]: ", ".join(
                [block["section"], *([block["label"]] if "label" in block else []), f"p. {block['page']}"]
            ) for block in blocks
        },
    })
    article_path.parent.mkdir(parents=True, exist_ok=True)
    sources_path.parent.mkdir(parents=True, exist_ok=True)
    article_path.write_text(json.dumps(article, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    sources_path.write_text("".join(json.dumps(source, ensure_ascii=False) + "\n" for source in sources), encoding="utf-8")


if __name__ == "__main__":
    main()
