from pathlib import Path
from urllib.parse import urlparse
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1]
def reference(c):
    u=urlparse(c['url']);h=(u.hostname or '').lower()
    if u.scheme not in ('http','https') or u.username is not None or u.password is not None:return []
    if not(h=='archive.org' and u.path[0:12]=='/developers/' or h=='help.archive.org'):return []
    t=c['title'].lower();s=c['excerpt'].lower()
    if all((t+' '+s).find(x)<0 for x in ['api','developer','documentation']):return []
    root=u.path in ('/developers/','/developers/index.html');result=[]
    if t.find('search')>=0 or root and s.find('search')>=0:result+=['search']
    if t.find('metadata')>=0 or not root and s.find('metadata api')>=0:result+=['metadata']
    return result
def reference_first(candidates):
    output=[]
    for i,c in enumerate(candidates):
        p=reference(c)
        if any(all(x not in reference(candidates[j]) for j in output) for x in p):output.append(i)
    return output
def read(p):return json.loads((R/p).read_text(encoding='utf8'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def stamp(s):return datetime.fromisoformat(s.replace(' UTC','+00:00'))
def main():
    bindings={}
    for n in ['preregistration','code_freeze']:
        for p,h in read(f'data/metadata/LR134_{n}.json')['bindings'].items():assert sha(p)==h,p;bindings[p]=h
    reg=read('data/metadata/LR134_preregistration.json');q=read('results/LR134/v1/qualification.json');e=read('results/LR134/v1/evidence_freeze.json');l=read('literature/notes/LR134/call_and_selection_ledger.json');assert e['selection']==l and e['scope_closed']
    for p,h in e['bindings'].items():assert sha(p)==h,p;bindings[p]=h
    assert q['status']=='PASS' and len(q['fixtures'])==10 and q['invalid_plans']==5
    for f in q['fixtures']:assert reference(f['candidate'])==f['expected']==f['producer']==f['independent']
    assert reference_first(q['selection']['candidates'])==q['selection']['expected']
    candidates=l['candidates'];calls=l['calls'];assert reference_first(candidates)==l['selected_candidate_indices']
    end=-1
    for c in candidates:
        assert reference(c)==c['purposes'];s=read(c['source_note'])['result'];assert s[c['excerpt_start']:c['excerpt_end']]==c['excerpt'] and c['title'] in c['excerpt'] and c['url'] in c['excerpt'] and c['excerpt_start']>=end;end=c['excerpt_end']
    assert 1<=len(calls)<=3 and calls[0]['kind']=='search' and calls[0]['args']==reg['search_arguments'] and [c['candidate_index'] for c in calls[1:]]==l['selected_candidate_indices']
    previous=stamp(read('data/metadata/LR134_code_freeze.json')['utc']);seen=set()
    for i,c in enumerate(calls):
        intent=read(c['intent']);ret=read(c['return']);assert c['args']==intent['args']==ret['args'] and intent['kind']==c['kind'] and previous<stamp(intent['utc'])<=stamp(ret['utc'])<stamp(e['utc']);previous=stamp(ret['utc'])
        if i:
            assert c['kind']=='record' and set(c['args'])=={'open','response_length'} and len(c['args']['open'])==1 and set(c['args']['open'][0])=={'ref_id'}
            target=c['args']['open'][0]['ref_id'];assert target==candidates[c['candidate_index']]['url'] and target not in seen;seen.add(target)
    for a in l['anchors']:assert read(a['source'])['result'][a['start']:a['end']]==a['literal']
    assert l['documentation_only'] and l['actual_catalogue_queries']==0 and l['no_original_work_or_rules_admitted']
    x=read('data/metadata/LR134_exposure_log.json');assert x['search_queries']==1 and x['record_opens']==len(calls)-1 and not x['pristine_claim'] and all(x[k]==0 for k in ['API_queries','ordinary_GETs','image_views','explicit_OCR','protected_body_reads','new_native_images'])
    for tag in ['registration','qualification','code_freeze','search_prepare','evidence_freeze']:
        g=read(f'logs/storage_resume_2026_10_03/LR134_{tag}_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
    v=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',P0='PASS_SCOPED_DOCUMENT_RECORD_PROVENANCE',gates=l['gates'],checked_bindings=len(bindings),candidates=len(candidates),selected=l['selected_candidate_indices'],managed_calls=len(calls),anchors=len(l['anchors']),scope_closed=True,producer_imports=False,external_peer_review=False,limits='Official docs metadata/syntax and exact literal selection/arguments/hash/anchor checks, not executed API behavior or actual historical item/rule admission')
    with (R/'results/LR134/v1/independent_audit.json').open('x',encoding='utf8') as f:json.dump(v,f,indent=2);f.write('\n')
    print(json.dumps(v))
if __name__=='__main__':main()
