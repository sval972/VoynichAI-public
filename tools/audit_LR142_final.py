from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.LR142_reference import reference_validate,reference_span
read=lambda p:json.loads((R/p).read_text(encoding='utf8'))
sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
stamp=lambda x:datetime.fromisoformat(x.replace(' UTC','+00:00'))
def main():
    b={}
    for name in ['preregistration','code_freeze']:
        for p,h in read(f'data/metadata/LR142_{name}.json')['bindings'].items():assert sha(p)==h,p;b[p]=h
    reg=read('data/metadata/LR142_preregistration.json');q=read('results/LR142/v1/qualification.json');e=read('results/LR142/v1/evidence_freeze.json');l=read('literature/notes/LR142/document_ledger.json')
    assert q['status']=='PASS' and q['no_network'] and e['scope_closed'] and e['ledger']==l
    for f in q['valid_plan_fixtures']:assert reference_validate(f['calls'],reg['expected_arguments'])
    for f in q['invalid_plan_fixtures']:
        try:reference_validate(f,reg['expected_arguments'])
        except ValueError:pass
        else:raise AssertionError('invalid prefix')
    for f in q['span_fixtures']:
        if f['valid']:assert reference_span(f['source'],f['literal'],f['start'])==f['expected']
        else:
            try:reference_span(f['source'],f['literal'],f['start'])
            except ValueError:pass
            else:raise AssertionError('invalid anchor')
    for p,h in e['bindings'].items():assert sha(p)==h,p;b[p]=h
    calls=l['calls'];assert reference_validate(calls,reg['expected_arguments'])
    previous=stamp(read('data/metadata/LR142_code_freeze.json')['utc'])
    for i,c in enumerate(calls):
        intent=read(c['intent']);ret=read(c['return']);assert c['args']==intent['args']==ret['args']==reg['expected_arguments'][i] and intent['kind']==ret['kind']=='document' and intent['index']==ret['index']==i
        assert previous<stamp(intent['utc'])<=stamp(ret['utc'])<stamp(e['utc']);previous=stamp(ret['utc'])
        d=read(c['decision']);assert d['document_index']==i and stamp(ret['utc'])<=stamp(d['utc'])
        for a in c['anchors']:assert reference_span(ret['result'],a['literal'],a['start'])=={k:a[k] for k in ['start','end','literal']}
        if i:
            prior=read(calls[i-1]['decision']);assert prior['allow_next_document'] and not prior['shared_block'] and stamp(prior['utc'])<stamp(intent['utc'])
    if len(calls)==1:assert read(calls[0]['decision'])['shared_block'] and not read(calls[0]['decision'])['allow_next_document']
    x=read('data/metadata/LR142_exposure_log.json');assert x['managed_calls']==len(calls) and not x['pristine_claim']
    assert all(x[k]==0 for k in ['search_queries','clicks','finds','ordinary_GETs','API_queries','image_views','protected_body_reads','new_native_images','object_downloads','form_submissions','rule_argument_adoption'])
    assert l['no_tenant_metadata_admitted'] and l['samples_not_actual_tenant'] and l['old_failed_routes_closed'] and l['public_access_separate_from_syntax']
    for tag in ['registration','qualification','code_freeze','evidence_freeze']+[f'doc_{i:02d}_prepare' for i in range(len(calls))]:
        g=read(f'logs/storage_resume_2026_10_03/LR142_{tag}_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
    out=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_SCOPED_LITERAL_DOCUMENT_RECORDS',P0='PASS_SCOPED_PROVENANCE',gates=l['gates'],checked_bindings=len(b),managed_calls=len(calls),anchors=sum(len(c['anchors']) for c in calls),source_exposure=x['actual_managed_return_exposure'],producer_imports=False,external_peer_review=False,scope_closed=True,limits='Same-agent argument/anchor/hash/time/budget checks, not external technical review, actual public tenant data or witness/encoder identity')
    with (R/'results/LR142/v1/independent_audit.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2);f.write('\n')
    print(json.dumps(out))
if __name__=='__main__':main()
