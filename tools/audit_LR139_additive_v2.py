"""Additive protocol-failure auditor; imports no producer or diagnostic writer."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,re,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.LR139_reference import reference_decision
read=lambda p:json.loads((R/p).read_text(encoding='utf8'))
sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
stamp=lambda x:datetime.fromisoformat(x.replace(' UTC','+00:00'))
def main():
    b={}
    for name in ['preregistration','code_freeze','failure_addendum_freeze_v2']:
        for p,h in read(f'data/metadata/LR139_{name}.json')['bindings'].items():assert sha(p)==h,p;b[p]=h
    reg=read('data/metadata/LR139_preregistration.json');intent=read('literature/notes/LR139/01_initial_intent.json');ret=read('literature/notes/LR139/01_initial_return.json');s=ret['result'];d=read('results/LR139/v1/displayed_host_diagnostic_v2.json')
    assert intent['args']==ret['args']==reg['initial_arguments'] and intent['kind']==ret['kind']=='initial'
    assert stamp(read('data/metadata/LR139_code_freeze.json')['utc'])<stamp(intent['utc'])<=stamp(ret['utc'])<stamp(read('data/metadata/LR139_failure_addendum_freeze_v2.json')['utc'])<stamp(d['utc'])
    c=d['counterexample'];assert s[c['start']:c['end']]==c['literal'] and c['literal']==f"\ue200cite\ue202{c['id']}\u2020{c['label']}\u2020{c['displayed_domain']}\ue201"
    assert c['id']==23 and c['url'] is None and c['displayed_domain']=='tecabml.contentdm.oclc.org'
    assert reference_decision(c,1,[])==d['original_producer']==d['original_reference'] and d['original_reference']['eligible'] and not d['protocol_expected_eligible']
    host=c['displayed_domain'].casefold();assert re.fullmatch('[a-z0-9.-]+',host) and host!='bmlonline.it' and not host.endswith('.bmlonline.it')
    assert d['actual_managed_calls']==1 and d['child_actions']==0 and d['original_node_and_final_checks_unrun'] and sha('literature/notes/LR139/01_initial_return.json')==d['original_source_sha256']
    notes=R/'literature/notes/LR139';assert [p.name for p in notes.glob('*_intent.json')]==['01_initial_intent.json'] and [p.name for p in notes.glob('*_return.json')]==['01_initial_return.json']
    assert not (R/'results/LR139/v1/independent_audit.json').exists() and not list((R/'results/LR139/v1').glob('node_check_*.json'))
    e=read('results/LR139/v1/failure_evidence_freeze_v2.json');l=read('literature/notes/LR139/failure_ledger_v2.json');assert e['ledger']==l and e['scope_closed']
    for p,h in e['bindings'].items():assert sha(p)==h,p;b[p]=h
    for a in l['anchors']:assert s[a['start']:a['end']]==a['literal']
    x=read('data/metadata/LR139_exposure_log_v2.json');assert x['managed_calls']==1 and x['initial_portal_opens']==2 and x['child_actions']==0 and x['search_queries']==0 and not x['pristine_claim']
    assert all(x[k]==0 for k in ['ordinary_GETs','image_views','protected_body_reads','new_native_images','object_downloads','form_submissions','rule_argument_adoption'])
    for tag in ['registration_v1','qualification_v1','code_freeze_v1','initial_prepare_v1','failure_addendum_freeze_v2','displayed_host_diagnostic_v2','failure_evidence_freeze_v2']:
        g=read(f'logs/storage_resume_2026_10_03/LR139_{tag}_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
    out=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_ADDITIVE_FAILURE_PRESERVATION',P0='PARTIAL_QUALIFICATION_GAP_DISPLAYED_HOST',P1=dict(Oxford='NOT_READY_PROVIDER_FETCH_403',Florence='OFFICIAL_LIBRARY_HOME_METADATA_ONLY'),P2='NOT_READY_NO_CHILD_NAVIGATION_ADMITTED',checked_bindings=len(b),managed_calls=1,child_actions=0,original_final_and_node_checks_unrun=True,original_qualification_not_full_protocol_certification=True,source_anchors=len(l['anchors']),external_peer_review=False,producer_imports=False,post_exposure_diagnostic=True,limits='Additive record/domain counterexample check, not completion of original frozen protocol or catalogue/witness identity')
    with (R/'results/LR139/v1/independent_audit_v2.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2);f.write('\n')
    print(json.dumps(out))
if __name__=='__main__':main()
