"""Generate submission JSONL from confirmed records without imputing human time."""
from pathlib import Path
import json

root = Path(__file__).resolve().parents[1]
review, sub = root / 'data/review', root / 'data/submission'
def read(path):
    return json.loads(path.read_text(encoding='utf-8'))
def jsonl(path):
    return [json.loads(l) for l in path.read_text(encoding='utf-8').splitlines() if l.strip()]
def write(name, rows):
    (sub/name).write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows),encoding='utf-8')
def annotation(r, method, who, by=None, changes=None, status='draft', minutes=None):
    return dict(instance_id=r['instance_id'],method=method,verdict=r['verdict'],
        supporting_eids=r['supporting_eids'],rationale=r.get('rationale',r.get('rationale_short')),
        annotator_id=who,reviewer_id=by,changes_from_raw=changes or [],review_status=status,human_minutes=minutes)
tta=read(review/'tta_student_manual_attestation.json')
assert tta['rows_match_original_according_to_student']
cub=read(review/'cub_teammate_original_manual.json')
def account(identifier):
    return 'devinek1d' if identifier.startswith('alfarra_') else 'qwxlyx'
manual_timing={**tta.get('original_manual_human_minutes_by_claim',{}),**(cub.get('per_claim_minutes') or {})}
manual=[annotation(r,'manual',account(r['instance_id']),minutes=manual_timing.get(r['instance_id'])) for r in tta['annotations']+cub['annotations']]
write('manual.jsonl',manual)
t_corr=jsonl(review/'tta_student_model_corrections.jsonl')
c_corr=read(review/'cub_teammate_model_corrections.json')
fixes=[dict(x,instance_id=r['instance_id']) for r in t_corr for x in r['responses']]+c_corr['responses']
for method,dest in [('baseline','llm_corrected'),('agent','agent_corrected')]:
    records=[]
    raw={x['instance_id']:x for x in jsonl(sub/('llm_raw.jsonl' if method=='baseline' else 'agent_raw.jsonl'))}
    for r in fixes:
        if r['method']!=method: continue
        model=raw[r['instance_id']]
        assert model['verdict']==r['raw_verdict'] and model['predicted_eids']==r['raw_eids'],r['instance_id']
        changed=r['changes_from_raw']
        changes=[]
        if changed['verdict_changed']:
            changes.append(f"verdict: {model['verdict']} -> {r['verdict']}")
        changes.extend(f"supporting_eids: remove {bid}" for bid in changed['remove_eids'])
        changes.extend(f"supporting_eids: add {bid}" for bid in changed['add_eids'])
        records.append(annotation(r,dest,account(r['instance_id']),account(r['instance_id']),changes,'resolved'))
    write(dest+'.jsonl',records)
agreed=read(root/'reports/agreed-results.json')['final_annotations']
cub_review={r['instance_id']:r['minutes'] for r in jsonl(review/'cub_danis_cross_review.jsonl')}
tta_review=read(review/'tta_teammate_cross_review_time.json')['minutes_by_claim']
peer_minutes={**cub_review,**tta_review}
final=[annotation(r,'final',r['annotator_id'],r['reviewer_id'],status=r['review_status'],
    minutes=peer_minutes.get(r['instance_id'])) for r in agreed]
write('final_annotations.jsonl',final)
times={
    'tta_original_manual_minutes':tta['original_manual_human_minutes'],
    'tta_original_manual_by_claim_minutes':tta.get('original_manual_human_minutes_by_claim',{}),
    'cub_original_manual_by_claim_minutes':cub.get('per_claim_minutes'),
    'cub_original_manual_total_minutes':cub['total_human_minutes'],
    'tta_both_model_methods_by_claim':{r['instance_id']:r['minutes'] for r in t_corr},
    'cub_both_model_methods_total_minutes':c_corr['total_human_minutes'],
    'cub_both_model_methods_by_claim':c_corr.get('per_claim_minutes'),
    'tta_later_source_verification_total_minutes':sum(r['human_minutes'] for r in jsonl(review/'tta_student_review.jsonl') if r['human_minutes'] is not None) or None,
    'cub_cross_review_by_claim_minutes':cub_review,
    'tta_teammate_cross_review_by_claim_minutes':tta_review,
    'notes':['null: отдельный замер для этой строки не предоставлен','В final_annotations указано время перекрёстных проверок: Даниса по CUB и напарника по TTA.',
             'Время двух методов не разбито: суммы не годятся для сравнения трудозатрат LLM и агента.']
}
(sub/'human_time_summary.json').write_text(json.dumps(times,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
