"""Independent stored-node/call audit; producer and node writer never imported."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.LR139_reference import reference_destination,reference_decision,reference_first
read=lambda p:json.loads((R/p).read_text(encoding='utf8'))
sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
stamp=lambda s:datetime.fromisoformat(s.replace(' UTC','+00:00'))
def main():
    bindings={}
    for name in ['preregistration','code_freeze']:
        for p,h in read(f'data/metadata/LR139_{name}.json')['bindings'].items():assert sha(p)==h,p;bindings[p]=h
    q=read('results/LR139/v1/qualification.json');assert q['status']=='PASS' and q['no_network']
    for f in q['link_fixtures']:assert reference_decision(f['link'],f['root'],f['used'])==f['producer']==f['independent'] and f['producer']['eligible']==f['expected']
    for f in q['destination_fixtures']:assert reference_destination(f['url'],f['root'],f['visited'])==f['expected']
    for f in q['selection_fixtures']:assert reference_first(f['links'],f['root'],f['used'])==f['expected']
    e=read('results/LR139/v1/evidence_freeze.json');l=read('literature/notes/LR139/call_and_node_ledger.json');assert e['scope_closed'] and e['ledger']==l
    for p,h in e['bindings'].items():assert sha(p)==h,p;bindings[p]=h
    reg=read('data/metadata/LR139_preregistration.json');calls=l['calls'];assert 1<=len(calls)<=5 and calls[0]['kind']=='initial' and calls[0]['args']==reg['initial_arguments']
    initial=read(calls[0]['return']);nodes={};children=[];seen_roots=[]
    for path in l['nodes']:
        n=read(path);idx=n['root']*3+n['depth'];assert path==f'literature/notes/LR139/node_{idx:02d}.json' and 0<=n['depth']<=2 and n['root'] in (0,1)
        assert idx not in nodes;nodes[idx]=n;seen_roots.append(n['root']);s=read(n['source_note'])['result']
        check=read(f'results/LR139/v1/node_check_{idx:02d}.json');assert check['status']=='PASS' and check['node_sha256']==sha(path) and check['source_sha256']==sha(n['source_note'])
        assert reference_destination(n['resolved_url'],n['root'],n['visited_urls'])==n['destination_status']
        last=-1
        for link in n['links']:
            assert link['source_ref']==n['source_ref'] and reference_decision(link,n['root'],n['used'])==link['decision']
            a=link['start'];b=link['end'];assert a>=last and s[a:b]==link['literal'] and link['literal']==f"\ue200cite\ue202{link['id']}\u2020{link['label']}\ue201";last=b
        for a in n['anchors']:assert s[a['start']:a['end']]==a['literal']
        first=reference_first(n['links'],n['root'],n['used']);assert first==n['first_eligible_index']
        permitted=first if n['depth']<2 and n['destination_status']=='INSTITUTIONAL' and not n['access_stop'] else None;assert permitted==n['chosen_index']
        if n['depth']==0:assert n['source_note']==calls[0]['return'] and n['visited_urls']==[] and n['used']==[]
        else:
            parent=nodes[idx-1];chosen=parent['links'][parent['chosen_index']]
            assert n['used']==parent['used']+[[chosen['source_ref'],chosen['id']]]
            assert n['visited_urls']==parent['visited_urls']+[parent['resolved_url']]
    assert 0 in nodes and 3 in nodes and seen_roots==sorted(seen_roots)
    previous=stamp(read('data/metadata/LR139_code_freeze.json')['utc']);counts=[0,0];last_root=0
    for i,c in enumerate(calls):
        a=read(c['intent']);b=read(c['return']);assert a['args']==b['args']==c['args'] and a['kind']==c['kind'] and type(b['result']) is str and b['result']
        assert previous<stamp(a['utc'])<=stamp(b['utc'])<stamp(e['utc']);previous=stamp(b['utc'])
        if i:
            root=c['root'];assert type(root) is int and root in (0,1) and root>=last_root;last_root=root;counts[root]+=1;assert counts[root]<=2 and c['depth']==counts[root]
            parent_idx=root*3+c['depth']-1;parent=nodes[parent_idx];selected=parent['links'][parent['chosen_index']]
            assert c['args']==dict(click=[dict(ref_id=selected['source_ref'],id=selected['id'])],response_length='long')
            assert stamp(read(f'results/LR139/v1/node_check_{parent_idx:02d}.json')['utc'])<stamp(a['utc'])
            assert nodes[parent_idx+1]['source_note']==c['return'];children.append(parent_idx)
    assert sorted(children)==sorted(idx for idx,n in nodes.items() if n['chosen_index'] is not None)
    for root in (0,1):assert sum(n['root']==root for n in nodes.values())==counts[root]+1
    x=read('data/metadata/LR139_exposure_log.json');assert x['managed_calls']==len(calls) and x['initial_portal_opens']==2 and x['child_actions']==sum(counts) and not x['pristine_claim']
    assert all(x[k]==0 for k in ['search_queries','ordinary_GETs','image_views','explicit_OCR','protected_body_reads','new_native_images','object_downloads','form_submissions','rule_argument_adoption'])
    assert l['prior_failed_scopes_closed'] and l['no_witness_merge'] and l['no_language_key_claim']
    for a in l['anchors']:assert read(a['source'])['result'][a['start']:a['end']]==a['literal']
    tags=['registration','qualification','code_freeze','initial_prepare','evidence_freeze']+[f'node_check_{i:02d}' for i in nodes]
    for tag in tags:
        g=read(f'logs/storage_resume_2026_10_03/LR139_{tag}_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
    out=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_SCOPED_NAVIGATION_RECORDS',P0='PASS_SCOPED_PROVENANCE',checked_bindings=len(bindings),managed_calls=len(calls),child_counts=counts,nodes=sorted(nodes),gates=l['gates'],anchors=len(l['anchors']),source_exposure=x['actual_managed_return_exposure'],producer_imports=False,external_peer_review=False,scope_closed=True,limits='Same-agent separate stored provenance/choice/domain/budget checks; no human-source certification, witness identity, complete encoder or historical truth')
    with (R/'results/LR139/v1/independent_audit.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2);f.write('\n')
    print(json.dumps(out))
if __name__=='__main__':main()
