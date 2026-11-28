"""Build SciAudit blocks from the official HTML and PDF of arXiv:1512.03385v1."""

import argparse
from collections import Counter
import json
from pathlib import Path
import re

from bs4 import BeautifulSoup
import pymupdf


PAPER_ID = "arxiv-1512.03385v1"
TITLE = "Deep Residual Learning for Image Recognition"
SOURCE = {
    "url": "https://arxiv.org/abs/1512.03385v1",
    "doi": "10.48550/arXiv.1512.03385",
    "authors": ["Kaiming He", "Xiangyu Zhang", "Shaoqing Ren", "Jian Sun"],
    "year": 2015,
}
CAPTION_PAGES = {
    "Table": (5, 5, 6, 6, 6, 7, 8, 8, 11, 11, 11, 11, 12, 12),
    "Figure": (1, 2, 4, 5, 6, 8, 8),
}
SHORT_BLOCK_PAGES = {
    "1 Introduction": 1,
    "2 Related Work": 2,
    "3.4 Implementation": 4,
    "4 Experiments": 4,
    "References": 9,
    "Appendix C ImageNet Localization": 12,
    "S3.E1": 3,
    "S3.E2": 3,
    "A1.p4.1": 10,
    "A1.p6.1": 10,
    "A2.p2.1": 10,
    "A2.p8.1": 11,
    "A2.p10.1": 11,
}
BLOCKS = (
    ".ltx_title, .ltx_p, figcaption.ltx_caption, table.ltx_tabular, "
    "table.ltx_equation, .ltx_bibitem, .ltx_creator, .ltx_role_affiliation, "
    ".ltx_role_footnote"
)


def clean(text):
    return " ".join(text.replace("\u00ad", "").split())


def words(text):
    text = re.sub(r"-\s*\n\s*(?=[a-z])", "", text.casefold())
    return re.findall(r"[a-z0-9]+", text)


def phrases(tokens):
    return Counter(zip(tokens, tokens[1:], tokens[2:], tokens[3:]))


def page_for(text, page_phrases):
    query = phrases(words(text))
    scores = [sum((query & page).values()) for page in page_phrases]
    ranked = sorted(range(len(scores)), key=lambda index: -scores[index])
    first, second = ranked[:2]
    if scores[first] == 0:
        return None
    if abs(first - second) == 1 and scores[second] >= max(5, scores[first] * 0.35):
        return f"{min(first, second) + 1}–{max(first, second) + 1}"
    return first + 1


def caption_label(caption):
    return re.match(r"(?:Table|Figure) \d+", clean(caption.get_text())).group()


def table_text(table):
    lines = []
    for row in table.select("tr"):
        if row.find_parent("table") is not table:
            continue
        cells = []
        for cell in row.find_all(["td", "th"], recursive=False):
            value = clean(cell.get_text())
            span = ", ".join(
                f"{axis}={cell[axis]}" for axis in ("rowspan", "colspan") if cell.has_attr(axis)
            )
            cells.append(f"{value} [{span}]" if span else value)
        if cells:
            lines.append(" | ".join(cells))
    return "\n".join(lines)


def make_blocks(html, pdf):
    soup = BeautifulSoup(html, "html.parser")
    article = soup.select_one("article.ltx_document")
    if article is None or clean(article.select_one("h1").get_text()) != TITLE:
        raise ValueError("The HTML must be the official arXiv:1512.03385v1 article.")
    with pymupdf.open(pdf) as document:
        page_texts = [page.get_text() for page in document]
    if len(page_texts) != 12 or TITLE not in page_texts[0]:
        raise ValueError("The PDF must be the 12-page arXiv:1512.03385v1 article.")
    page_phrases = [phrases(words(text)) for text in page_texts]

    for formula in article.select("math"):
        formula.replace_with(formula.get("alttext") or formula.get_text())
    for superscript in article.select("sup"):
        superscript.replace_with(f"^{{{clean(superscript.get_text())}}}")
    for subscript in article.select("sub"):
        subscript.replace_with(f"_{{{clean(subscript.get_text())}}}")

    blocks = []
    for node in article.select(BLOCKS):
        if node.find_parent(["td", "th"]):
            continue
        if node.find_parent(class_="ltx_role_footnote"):
            continue
        text = clean(node.get_text())
        if "ltx_p" in node.get("class", []) and node.select_one(".ltx_note_outer"):
            paragraph = BeautifulSoup(str(node), "html.parser")
            for note_body in paragraph.select(".ltx_note_outer"):
                note_body.decompose()
            text = clean(paragraph.get_text())
        if not text:
            continue
        block = {"bid": node.get("id", f"b{len(blocks) + 1:03d}"), "kind": "text", "text": text}
        section = node.find_parent(["section", "div"], class_=[
            "ltx_subsection", "ltx_section", "ltx_appendix", "ltx_bibliography", "ltx_abstract"
        ])
        heading = section.find(re.compile(r"^h[1-6]$"), recursive=False) if section else None
        block["section"] = clean(heading.get_text()) if heading else "Front matter"

        caption = None
        classes = node.get("class", [])
        if "ltx_caption" in classes:
            block["kind"] = "caption"
            caption = node
        elif "ltx_tabular" in classes:
            figure = node.find_parent("figure", class_="ltx_table")
            if figure is None:
                continue
            block["kind"] = "table"
            caption = node.find_next("figcaption")
            if caption is None or caption.find_parent("figure") is not figure:
                raise ValueError(f"Missing caption for {node['id']}")
            block["text"] = f"{caption_label(caption)}\n{table_text(node)}"
        elif "ltx_title" in classes:
            block["kind"] = "heading"
        elif "ltx_equation" in classes:
            block["kind"] = "other"
            block["label"] = f"Equation {node['id'].rsplit('E', 1)[-1]}"
        elif "ltx_role_footnote" in classes:
            block["kind"] = "other"
            block["text"] = clean(node.select_one(".ltx_note_content").get_text())

        if caption is not None:
            label = caption_label(caption)
            category, number = label.split()
            block["label"] = label
            block["page"] = CAPTION_PAGES[category][int(number) - 1]
        elif block["section"] in {"Front matter", "Abstract"}:
            block["page"] = 1
        else:
            page = SHORT_BLOCK_PAGES.get(block["bid"]) or SHORT_BLOCK_PAGES.get(text)
            if page is None:
                page = page_for(text, page_phrases)
            if page is not None:
                block["page"] = page
        blocks.append(block)
    return blocks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("html", type=Path)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--data", type=Path, default=Path("data"))
    args = parser.parse_args()

    blocks = make_blocks(args.html.read_bytes(), args.pdf)
    paper = {"paper_id": PAPER_ID, "title": TITLE, "source": SOURCE, "blocks": blocks}
    locations = {
        block["bid"]: ", ".join(
            part for part in (
                block["section"],
                block.get("label"),
                f"p. {block['page']}" if "page" in block else None,
            ) if part
        ) for block in blocks
    }
    source = {
        "paper_id": PAPER_ID,
        "title": TITLE,
        "source": SOURCE["url"],
        "authors": SOURCE["authors"],
        "year": SOURCE["year"],
        "locations": locations,
    }
    paper_path = args.data / "papers" / f"{PAPER_ID}.json"
    sources_path = args.data / "submission" / "paper_sources.jsonl"
    sources = []
    if sources_path.exists():
        sources = [json.loads(line) for line in sources_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    for index, existing in enumerate(sources):
        if existing["paper_id"] == PAPER_ID:
            sources[index] = source
            break
    else:
        sources.append(source)
    paper_path.parent.mkdir(parents=True, exist_ok=True)
    sources_path.parent.mkdir(parents=True, exist_ok=True)
    paper_path.write_text(json.dumps(paper, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    sources_path.write_text("".join(json.dumps(record, ensure_ascii=False) + "\n" for record in sources), encoding="utf-8")


if __name__ == "__main__":
    main()
