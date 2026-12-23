from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.LR143_reference import text,decide,choose,parse,blocked,host,validate,anchor
read=lambda p:json.loads((R/p).read_text())
sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
stamp=lambda s:datetime.fromisoformat(s.replace(' UTC','+00:00'))
def main():
    bindings={}
    for name in ['preregistration','code_freeze']:
        for p,h in read(f'data/metadata/LR143_{name}.json')['bindings'].items():assert sha(p)==h,p;bindings[p]=h
    reg=read('data/metadata/LR143_preregistration.json');q=read('results/LR143/v1/qualification.json');assert q['status']=='PASS' and q['no_network']
    for f in q['wrapper_cases']:assert list(text(f['value']))==f['expected']
    for f in q['decision_cases']:assert decide(f['value'])==f['expected']
    assert choose(q['priority_pool'])==q['priority_expected']
    for f in q['parse_cases']:assert parse(f['text'])==f['expected']
    for f in q['stop_cases']:assert blocked(f['text'])==f['expected']
    for f in q['plan_cases']:
        try:validate(f['calls'],q['plan_arguments'],q['plan_URLs'])
        except ValueError:assert not f['valid']
        else:assert f['valid']
    for f in q['anchor_cases']:
        try:a=anchor(f['source'],f['literal'],f['start'])
        except ValueError:assert not f['valid']
        else:assert f['valid'] and a==f['expected']
    for d in q['prepare_driver_cases']:
        prefix=R/d['prefix']/'literature/notes/LR143';assert len(list(prefix.glob('*_holding_intent.json')))==d['open_intents'] and d['no_actual_source']
    base='literature/notes/LR143';raw=read(base+'/00_search_return.json');s,wrapper=text(raw['tool_result']);selection=read(base+'/candidate_decisions.json');p=parse(s);assert all(selection[k]==v for k,v in p.items()) and selection['wrapper']==wrapper and selection['raw_return_sha256']==sha(base+'/00_search_return.json') and not selection['per_query_zero_counts_inferred']
    e=read('results/LR143/v1/evidence_freeze.json');l=read(base+'/ledger.json');assert e['scope_closed'] and e['ledger']==l
    for path,h in e['bindings'].items():assert sha(path)==h,path;bindings[path]=h
    urls=[p['candidates'][i]['url'] for i in p['selected']];assert l['selected_URLs']==urls and validate(l['calls'],reg['search_arguments'],urls)
    previous=stamp(read('data/metadata/LR143_code_freeze.json')['utc']);shared=blocked(s);anchors=0
    for i,c in enumerate(l['calls']):
        intent=read(c['intent']);ret=read(c['response']);assert intent['kind']==ret['kind']==c['kind'] and intent['index']==ret['index']==c['index'] and intent['args']==ret['args']==c['args'] and ret['source_tool']=='web.run'
        assert previous<stamp(intent['utc'])<=stamp(ret['utc'])<stamp(e['utc']);previous=stamp(ret['utc'])
        if i:
            assert not shared;body,_=text(ret['tool_result']);d=read(c['decision']);assert d['shared_block']==blocked(body) and d['index']==i-1
            assert stamp(ret['utc'])<=stamp(d['utc'])<stamp(e['utc']);previous=stamp(d['utc'])
            if d['readable']:assert not d['shared_block'] and host(d['actual_resolved_url']) is not None
            for a in d['anchors']:assert anchor(body,a['literal'],a['start'])=={k:a[k] for k in ['start','end','literal']};anchors+=1
            shared=d['shared_block']
    assert len(l['calls'])-1==len(urls) or shared
    ds=l['decisions'];P1='PRIMARY_HOLDING_METADATA_ONLY' if any(d['readable'] for d in ds) else 'NOT_READY';P2='VOLUME2_SCAN_LEAD_ONLY' if any(d['readable'] and d['catalogue_identity_supported'] and d['volume2_explicit'] for d in ds) else 'NOT_READY'
    assert l['gates']==dict(P1=P1,P2=P2,full_catalogue_read=False,manuscript_folio_range=False)
    tags=['registration_v1','qualification_v1','freeze_v1','search_prepare_v1','candidate_record_v1','evidence_freeze_v1']+[f'holding_{i:02d}_prepare_v1' for i in range(len(ds))]
    for tag in tags:
        g=read(f'logs/storage_resume_2026_10_03/LR143_{tag}_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
    out=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_SCOPED_BANDINI_HOLDING_RECORDS',P0='PASS_SCOPED_PROVENANCE',checked_bindings=len(bindings),managed_calls=len(l['calls']),queries=3,holding_opens=len(ds),candidate_headers=len(p['candidates']),unparsed_blocks=p['unparsed_blocks'],anchors=anchors,gates=l['gates'],ordinary_GETs=0,image_views=0,manuscript_or_protected_body=False,producer_imports=False,external_peer_review=False,semantic_reading='Same agent; anchors/arguments/finite gates checked, not independent historical interpretation',raw_managed_returns_not_origin_wire_bytes=True)
    with (R/'results/LR143/v1/independent_audit.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2);f.write('\n')
    print(json.dumps(out))
if __name__=='__main__':main()
