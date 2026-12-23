"""Separate source/link/state record audit; producer and node writer not imported."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.LR140_reference import reference_parse,reference_decision,reference_target,reference_first,reference_resolved,reference_choice
read=lambda p:json.loads((R/p).read_text(encoding='utf8'))
sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
stamp=lambda s:datetime.fromisoformat(s.replace(' UTC','+00:00'))
def main():
    bindings={}
    for name in ['preregistration','code_freeze']:
        for p,h in read(f'data/metadata/LR140_{name}.json')['bindings'].items():assert sha(p)==h,p;bindings[p]=h
    q=read('results/LR140/v1/qualification.json');assert q['status']=='PASS' and q['no_network'] and q['actual_exposed_LR139_regression']
    for f in q['parser_fixtures']:assert reference_parse(f['text'],f['source_ref'])==f['producer']==f['independent']
    for f in q['target_fixtures']:assert reference_target(f['link'])==f['expected']
    for f in q['link_fixtures']:assert reference_decision(f['link'],f['used'])==f['producer']==f['independent'] and f['producer']['eligible']==f['expected']
    for f in q['selection_fixtures']:assert reference_first(f['links'],f['used'])==f['expected']
    for f in q['context_fixtures']:assert reference_choice(f['node'])==f['expected']
    for f in q['return_fixtures']:assert reference_resolved(f['url'],f['visited'])==f['expected']
    reg=read('data/metadata/LR140_preregistration.json');l=read('literature/notes/LR140/call_and_node_ledger.json');e=read('results/LR140/v1/evidence_freeze.json')
    assert e['scope_closed'] and e['ledger']==l
    for p,h in e['bindings'].items():assert sha(p)==h,p;bindings[p]=h
    calls=l['calls'];assert 1<=len(calls)<=3 and calls[0]['kind']=='initial' and calls[0]['args']==reg['initial_arguments']
    assert len(l['nodes'])==len(calls);nodes=[];previous=stamp(read('data/metadata/LR140_code_freeze.json')['utc'])
    for depth,(path,call) in enumerate(zip(l['nodes'],calls)):
        assert path==f'literature/notes/LR140/node_{depth:02d}.json';n=read(path);nodes.append(n);assert n['depth']==depth and n['source_note']==call['return']
        s=read(n['source_note'])['result'];parsed=reference_parse(s,n['source_ref']);assert len(parsed)==len(n['links'])
        for raw,saved in zip(parsed,n['links']):assert raw=={k:v for k,v in saved.items() if k!='decision'} and saved['decision']==reference_decision(raw,n['used'])
        assert reference_resolved(n['resolved_url'],n['visited_urls'])==n['destination_status']
        assert n['first_eligible_index']==reference_first(n['links'],n['used']) and n['chosen_index']==reference_choice(n)
        check=read(f'results/LR140/v1/node_check_{depth:02d}.json');assert check['status']=='PASS' and check['node_sha256']==sha(path) and check['source_sha256']==sha(n['source_note'])
        if depth==0:assert n['used']==n['visited_urls']==[]
        else:
            parent=nodes[depth-1];selected=parent['links'][parent['chosen_index']]
            assert call['kind']=='child' and call['args']==dict(click=[dict(ref_id=selected['source_ref'],id=selected['id'])],response_length='long')
            assert n['used']==parent['used']+[[selected['source_ref'],selected['id']]] and n['visited_urls']==parent['visited_urls']+[parent['resolved_url']]
            assert stamp(read(f'results/LR140/v1/node_check_{depth-1:02d}.json')['utc'])<stamp(read(call['intent'])['utc'])
        intent=read(call['intent']);ret=read(call['return']);assert intent['args']==ret['args']==call['args'] and intent['kind']==call['kind'] and type(ret['result']) is str and ret['result']
        assert previous<stamp(intent['utc'])<=stamp(ret['utc'])<stamp(e['utc']);previous=stamp(ret['utc'])
        for a in n['anchors']:assert s[a['start']:a['end']]==a['literal']
    assert nodes[-1]['chosen_index'] is None
    for a in l['anchors']:assert read(a['source'])['result'][a['start']:a['end']]==a['literal']
    x=read('data/metadata/LR140_exposure_log.json');assert x['managed_calls']==len(calls) and x['child_actions']==len(calls)-1 and not x['pristine_claim']
    assert all(x[k]==0 for k in ['search_queries','ordinary_GETs','image_views','explicit_OCR','protected_body_reads','new_native_images','object_downloads','form_submissions','rule_argument_adoption'])
    assert l['old_failed_routes_closed'] and l['no_witness_merge'] and l['no_language_key_claim'] and l['initial_URL_is_explicit_root_hypothesis']
    for tag in ['registration','qualification','code_freeze','initial_prepare','evidence_freeze']+[f'node_check_{d:02d}' for d in range(len(nodes))]:
        g=read(f'logs/storage_resume_2026_10_03/LR140_{tag}_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
    out=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_SCOPED_DELEGATED_PORTAL_RECORDS',P0='PASS_SCOPED_PROVENANCE',checked_bindings=len(bindings),managed_calls=len(calls),child_actions=len(calls)-1,nodes=len(nodes),gates=l['gates'],anchors=len(l['anchors']),source_exposure=x['actual_managed_return_exposure'],producer_imports=False,external_peer_review=False,scope_closed=True,limits='Same-agent separate literal/state/provenance checks, not human-source certification, historic truth, witness identity or complete encoder')
    with (R/'results/LR140/v1/independent_audit.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2);f.write('\n')
    print(json.dumps(out))
if __name__=='__main__':main()
