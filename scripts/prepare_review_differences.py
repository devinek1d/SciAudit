"""Write a source-based worksheet for reviewing the two recorded Qwen outputs."""

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "data/review/qwen_review_worksheet.jsonl"


def index(relative_path):
    rows = [json.loads(line) for line in (ROOT / relative_path).read_bytes().splitlines() if line]
    indexed = {row['instance_id']: row for row in rows}
    if len(indexed) != len(rows):
        raise ValueError(f'Duplicate claim ID in {relative_path}')
    return indexed


def main():
    claims = index('data/submission/inputs.jsonl')
    sources = index('data/review/source_audit.jsonl')
    answers = {method: index(f'data/submission/{filename}_raw.jsonl')
               for method, filename in [('baseline', 'llm'), ('agent', 'agent')]}
    if any(group.keys() != claims.keys() for group in [sources, *answers.values()]):
        raise ValueError('The source audit and both Qwen outputs must cover every team claim.')
    records = []
    for key in claims:
        source = sources[key]
        for method, predictions in answers.items():
            raw = predictions[key]
            proposed = source['supporting_eids']
            cited = raw['predicted_eids']
            records.append({
                'instance_id': key, 'method': method,
                'raw_verdict': raw['verdict'], 'raw_eids': cited,
                'raw_rationale': raw['rationale_short'],
                'proposed_verdict': source['proposed_verdict'], 'proposed_eids': proposed,
                'reference_only_eids': [bid for bid in proposed if bid not in cited],
                'prediction_only_eids': [bid for bid in cited if bid not in proposed],
                'source_pdf': source['source_pdf'], 'pages': source['pages'],
                'source_note': source['note'], 'status': 'proposed_for_review',
            })
    OUTPUT.write_text(''.join(json.dumps(row, ensure_ascii=False) + '\n' for row in records),
                      encoding='utf-8', newline='\n')


if __name__ == '__main__':
    main()
