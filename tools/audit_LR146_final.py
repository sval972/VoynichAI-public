from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.LR146_reference import text,plan,observation
read=lambda p:json.loads((R/p).read_text(encoding='utf8'))
sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
def main():
    bindings={}
    for name in ['preregistration','code_freeze']:
        for p,h in read('data/metadata/LR146_'+name+'.json')['bindings'].items():assert sha(p)==h,p;bindings[p]=h
    b='literature/notes/LR146';reg=read('data/metadata/LR146_preregistration.json');freeze=read('data/metadata/LR146_code_freeze.json');intent=read(b+'/00_record_intent.json');ret=read(b+'/00_record_return.json');d=read(b+'/manual_record_observations.json');e=read('results/LR146/v1/evidence_freeze.json');l=read(b+'/ledger.json')
    assert e['ledger']==l and l['scope_closed'] and l['no_pointer_follow'] and l['actual_managed_calls']==1 and l['searches_or_followups']==0 and l['no_original_manuscript_or_rules_read']
    assert plan(intent['args']) and intent['args']==ret['args']==reg['open_arguments'] and intent['kind']==ret['kind']=='record' and ret['source_tool']=='web.run'
    assert freeze['utc']<intent['utc']<=ret['utc']<=d['utc']<e['utc'];s,w=text(ret['tool_result']);assert w==l['wrapper'] and sha(b+'/00_record_return.json')==l['raw_source_sha256']
    if s is None:assert d['unsupported_tool_shape']
    else:assert not d['unsupported_tool_shape']
    assert observation(s,d)==l['gates']
    for p,h in e['bindings'].items():assert sha(p)==h,p;bindings[p]=h
    for tag in ['LR146_registration_v1','LR146_qualification_v1','LR146_freeze_v1','LR146_record_prepare_v1','OP_LR146_evidence_freeze_v1']:
        for suffix in ['.log','_guard.json']:
            p='logs/storage_resume_2026_10_03/'+tag+suffix;bindings[p]=sha(p)
        g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
    assert len(list((R/b).glob('*_intent.json')))==len(list((R/b).glob('*_return.json')))==1
    out=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_SCOPED_ZDB_GATEWAY_RECORD',P0='PASS_SCOPED_PROVENANCE',gates=l['gates'],managed_calls=1,searches=0,pointer_follows=0,anchors=len(d['anchors']),bindings=bindings,checked_bindings=len(bindings),source_role='Catalogue metadata DEVELOPMENT; domain previously search exposed; root constructed navigation',raw_managed_result_not_origin_wire=True,original_manuscript_or_protected_or_native_body=False,external_review=False,semantic_reading='Single observer; literal spans/schema/provenance checks do not certify historical truth')
    with (R/'results/LR146/v1/independent_audit.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2);f.write('\n')
    print(json.dumps({k:out[k] for k in ['status','P0','gates','anchors','checked_bindings']}))
if __name__=='__main__':main()
