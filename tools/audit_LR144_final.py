from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.LR144_reference import text,parse,blocked,validate,gates,anchor,url
read=lambda p:json.loads((R/p).read_text(encoding='utf8'))
sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
def main():
    bindings={}
    for name in ['preregistration','code_freeze']:
        for p,h in read('data/metadata/LR144_'+name+'.json')['bindings'].items():assert sha(p)==h,p;bindings[p]=h
    reg=read('data/metadata/LR144_preregistration.json');e=read('results/LR144/v1/evidence_freeze.json');l=read('literature/notes/LR144/ledger.json');assert e['ledger']==l and l['scope_closed'] and l['no_pointer_follow']
    for p,h in e['bindings'].items():assert sha(p)==h,p;bindings[p]=h
    b='literature/notes/LR144';s,w=text(read(b+'/00_search_return.json')['tool_result']);p=parse(s);selection=read(b+'/candidate_decisions.json');assert all(selection[k]==v for k,v in p.items()) and selection['wrapper']==w and selection['source_sha256']==sha(b+'/00_search_return.json')
    urls=[p['candidates'][i]['url'] for i in p['selected']];assert l['selected_URLs']==urls and validate(l['calls'],reg['search_arguments'],urls);assert len(l['calls'])==len(urls)+1
    previous=read('data/metadata/LR144_code_freeze.json')['utc'];anchors=0
    for i,c in enumerate(l['calls']):
        intent=read(c['intent']);ret=read(c['response']);assert intent['kind']==ret['kind']==c['kind'] and intent['args']==ret['args']==c['args'] and ret['source_tool']=='web.run';assert previous<intent['utc']<=ret['utc']<e['utc'];previous=ret['utc']
        if i:
            assert not blocked(s);t,_=text(ret['tool_result']);d=read(c['decision']);assert d==l['decision'] and d['shared_stop']==blocked(t);assert previous<=d['utc']<e['utc'];previous=d['utc']
            if d['readable']:assert not d['shared_stop'] and url(d['actual_record_url'])
            for a in d['anchors']:assert anchor(t,a['literal'],a['start'])=={k:a[k] for k in ['start','end','literal']};anchors+=1
            if d['explicit_Arundel165_identifier']:assert any(a['role']=='ARUNDEL_IDENTIFIER' for a in d['anchors'])
            if d['relevant_treatise']:assert any(a['role']=='RELEVANT_TREATISE' for a in d['anchors'])
            if d['record_specific_public_pointer']:assert any(a['role']=='PUBLIC_POINTER' for a in d['anchors']) and d['public_pointer_literal']
    assert l['gates']==gates(p,s,l['decision'])
    tags=['LR144_registration_v1','LR144_qualification_v1','LR144_freeze_v1','LR144_search_prepare_v1','LR144_candidate_record_v1','OP_LR144_evidence_freeze_v1']+(['LR144_record_prepare_v1'] if urls else [])
    for tag in tags:
        for suffix in ['.log','_guard.json']:
            path='logs/storage_resume_2026_10_03/'+tag+suffix;bindings[path]=sha(path)
        g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
    assert len(list((R/b).glob('*_intent.json')))==len(l['calls']) and len(list((R/b).glob('*_return.json')))==len(l['calls'])
    out=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_SCOPED_ARUNDEL_CATALOGUE_RECORDS',P0='PASS_SCOPED_PROVENANCE',gates=l['gates'],managed_calls=len(l['calls']),queries=2,record_opens=len(urls),candidate_headers=len(p['candidates']),unparsed_blocks=p['unparsed_blocks'],anchors=anchors,bindings=bindings,checked_bindings=len(bindings),ordinary_GETs=0,PDF_or_image_or_original_manuscript_reads=0,protected_or_native_body=False,witness_independence='Arundel reported dependent on Oxford; not freshly collated',separate_code_not_external_review=True,raw_managed_return_not_origin_wire=True,no_per_query_counts_inferred=True)
    with (R/'results/LR144/v1/independent_audit.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2);f.write('\n')
    print(json.dumps({k:out[k] for k in ['status','P0','gates','managed_calls','record_opens','candidate_headers','anchors','checked_bindings']}))
if __name__=='__main__':main()
