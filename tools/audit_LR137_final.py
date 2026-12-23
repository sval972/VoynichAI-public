"""Separate reference and final stored-record auditor. No producer import."""
from pathlib import Path
from urllib.parse import urlparse
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1]
def reference(c):
    if not isinstance(c,dict) or any(not isinstance(c.get(k),str) or len(c[k])==0 for k in ('title','excerpt','url')):return dict(domain=None,role=None,eligible=False,status='INELIGIBLE_FIELDS')
    try:p=urlparse(c['url']);host=(p.hostname or '').lower()
    except ValueError:return dict(domain=None,role=None,eligible=False,status='INELIGIBLE_URL')
    domain=None
    for d in ['persee.fr','utoronto.ca','jhu.edu','mgh-bibliothek.de','bl.uk','ox.ac.uk']:
        a=host.split('.');b=d.split('.')
        if a[-len(b):]==b:domain=d;break
    if p.scheme not in ('http','https') or p.username is not None and p.username!='' or p.password is not None and p.password!='' or domain is None:return dict(domain=domain,role=None,eligible=False,status='INELIGIBLE_URL')
    old={'persee.fr':'/doc/scrip_0036-9772_2008_num_62_1_3985','bl.uk':'/catalog/040-002106719','mgh-bibliothek.de':'/dokumente/a/a147733.pdf'}
    if domain in old and p.path.rstrip('/')==old[domain]:return dict(domain=domain,role=None,eligible=False,status='EXCLUDED_PRIOR_ROUTE')
    def number(s,target):
        return any(s[i:i+len(target)]==target and (i==0 or not s[i-1].isdecimal()) and (i+len(target)==len(s) or not s[i+len(target)].isdecimal()) for i in range(len(s)))
    t=c['title'].casefold();s=(c['title']+' '+c['excerpt']).casefold();role=None
    if domain in ('persee.fr','utoronto.ca','jhu.edu','mgh-bibliothek.de') and t.find('did john of tilbury write an ars notaria')>=0 and s.find('haines')>=0 and number(s,'2008'):role='HAINES'
    if domain=='bl.uk' and all(x in s for x in ['12 c vi','royal']) and any(x in s for x in ['notaria','notoria']):role='ROYAL'
    if domain=='ox.ac.uk' and all(x in s for x in ['corpus','christi']) and number(s,'233') and any(x in s for x in ['notaria','notoria']):role='OXFORD'
    return dict(domain=domain,role=role,eligible=role is not None,status='PRIMARY_METADATA_LEAD_ONLY' if role is not None else 'INELIGIBLE_OR_AMBIGUOUS_ROLE')
def reference_first(cs):
    out=[]
    for i,c in enumerate(cs):
        d=reference(c)
        if d['eligible'] and all(reference(cs[j])['role']!=d['role'] for j in out):out.append(i)
    return out
def read(p):return json.loads((R/p).read_text(encoding='utf8'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def stamp(x):return datetime.fromisoformat(x.replace(' UTC','+00:00'))
def main():
    bindings={}
    for name in ['preregistration','code_freeze']:
        for p,h in read(f'data/metadata/LR137_{name}.json')['bindings'].items():assert sha(p)==h,p;bindings[p]=h
    reg=read('data/metadata/LR137_preregistration.json');q=read('results/LR137/v1/qualification.json');e=read('results/LR137/v1/evidence_freeze.json');l=read('literature/notes/LR137/call_and_selection_ledger.json')
    assert q['status']=='PASS' and q['no_network'] and e['scope_closed'] and e['ledger']==l
    for p,h in e['bindings'].items():assert sha(p)==h,p;bindings[p]=h
    for f in q['fixtures']:assert reference(f['candidate'])==f['producer']==f['independent'] and f['producer']['eligible']==f['expected']
    assert reference_first(q['selection']['candidates'])==q['selection']['expected']
    cs=l['candidates'];assert reference_first(cs)==l['selected_candidate_indices']
    saved=read('literature/notes/LR137/candidate_decisions.json');checked=read('results/LR137/v1/candidate_check.json')
    assert saved['candidates']==cs and saved['selected_candidate_indices']==l['selected_candidate_indices'] and checked['status']=='PASS'
    assert checked['candidate_decisions_sha256']==sha('literature/notes/LR137/candidate_decisions.json')
    last=-1
    for c in cs:
        assert reference(c)==c['decision'];s=read(c['source_note'])['result'];a=c['excerpt_start'];b=c['excerpt_end']
        assert a>=last and s[a:b]==c['excerpt'] and c['title'] in c['excerpt'] and c['url'] in c['excerpt'];last=b
    calls=l['calls'];assert 1<=len(calls)<=4 and calls[0]['kind']=='search' and calls[0]['args']==reg['search_arguments']
    assert [c['candidate_index'] for c in calls[1:]]==l['selected_candidate_indices']
    previous=stamp(read('data/metadata/LR137_code_freeze.json')['utc'])
    for i,c in enumerate(calls):
        intent=read(c['intent']);ret=read(c['return']);assert intent['args']==ret['args']==c['args'] and intent['kind']==c['kind']
        assert previous<stamp(intent['utc'])<=stamp(ret['utc'])<stamp(e['utc']);previous=stamp(ret['utc'])
        assert type(ret['result']) is str and ret['result']
        if i:
            assert c['kind']=='record' and c['args']==dict(open=[dict(ref_id=cs[c['candidate_index']]['url'])],response_length='long') and c['no_delivery_followed']
            assert stamp(checked['utc'])<stamp(intent['utc'])
        for a in c.get('metadata_anchors',[]):assert read(a['source'])['result'][a['start']:a['end']]==a['literal']
    for a in l['anchors']:assert read(a['source'])['result'][a['start']:a['end']]==a['literal']
    x=read('data/metadata/LR137_exposure_log.json');assert x['search_queries']==3 and x['managed_search_calls']==1 and x['record_opens']==len(calls)-1 and not x['pristine_claim']
    assert all(x[k]==0 for k in ['ordinary_GETs','clicks','finds','image_views','explicit_OCR','protected_body_reads','new_native_images','rule_argument_adoption'])
    assert l['prior_Archive_edition_lookup_closed'] and l['no_witness_merge'] and l['no_author_language_key_claim']
    for tag in ['registration','qualification','code_freeze','search_prepare','candidate_check','evidence_freeze']:
        g=read(f'logs/storage_resume_2026_10_03/LR137_{tag}_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
    v=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_SCOPED_METADATA_RECORDS',P0='PASS_SCOPED_PROVENANCE',gates=l['gates'],checked_bindings=len(bindings),candidates=len(cs),selected=l['selected_candidate_indices'],managed_calls=len(calls),anchors=len(l['anchors']),source_exposure=x['actual_managed_return_exposure'],scope_closed=True,producer_imports=False,external_peer_review=False,limits='Same-agent separate literal selection/hash/argument/time/anchor checks; not human reading certification, historical truth or complete encoder')
    with (R/'results/LR137/v1/independent_audit.json').open('x',encoding='utf8') as f:json.dump(v,f,indent=2);f.write('\n')
    print(json.dumps(v))
if __name__=='__main__':main()
