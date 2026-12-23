from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E964_io as io
from tools.E964_ledger_assembly import assemble
from tools.E964_claims_A import check as A
from tools.E964_claims_B import check as B
def prepare(static,synthetic=False):
 c=io.read(static);keys={'window_audit_path','reading_intent_path','reading_return_path','decisions_path','ledger_path','runtime_config_path','out','dest'};assert set(c)==keys and all(type(x)is str for x in c.values())
 if synthetic:assert all(io.local(p).is_relative_to(R/(io.BASE+'/qualification'))for p in [static,*c.values()])
 else:
  io.permit();assert static==io.BASE+'/claim_entry_config.json';assert c==actual_paths()
 assert all(not io.local(c[k]).exists()for k in ['ledger_path','runtime_config_path','out','dest'])
 a=io.read(c['window_audit_path']);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['window_ready']and a['all_owned_children_ended']
 frames={r['role']:io.read(r['result'])['result']for r in a['actors']};paths={r['role']:r['result']for r in a['actors']}
 for p,h in a['bindings'].items():
  if synthetic:assert io.local(p).is_relative_to(R/(io.BASE+'/qualification'))or p=='data/metadata/E964_tool_plan.json'
  assert io.sha(p)==h,p
 i=io.read(c['reading_intent_path']);ret=io.read(c['reading_return_path']);assert ret['status']=='COMPLETE_WINDOW'and ret['intent_SHA256']==io.sha(c['reading_intent_path'])and ret['projection_SHA256']==i['projection_SHA256']==io.sha(i['projection_path'])and i['window_audit_SHA256']==io.sha(c['window_audit_path'])and i['one_common_window']and ret['original_once']and ret['projection_scalars']==i['projection_scalars']and ret['source_window_scalars']==i['source_window_scalars']
 if synthetic:assert io.local(i['projection_path']).is_relative_to(R/(io.BASE+'/qualification'))
 ledger=assemble(io.read(c['decisions_path']),frames,io.sha(c['reading_return_path']));assert A(ledger,frames)==B(ledger,frames)
 io.write(c['ledger_path'],ledger)
 runtime=dict(window_audit_path=c['window_audit_path'],window_audit_SHA256=io.sha(c['window_audit_path']),reading_intent_path=c['reading_intent_path'],reading_return_path=c['reading_return_path'],reading_return_SHA256=io.sha(c['reading_return_path']),frame_paths=paths,ledger_path=c['ledger_path']);io.write(c['runtime_config_path'],runtime)
 return c
def actual_paths():return dict(window_audit_path=io.BASE+'/window_audit.json',reading_intent_path=io.BASE+'/reading/intent.json',reading_return_path=io.BASE+'/reading/return.json',decisions_path='data/metadata/E964_human_decisions.json',ledger_path=io.BASE+'/human_claim_ledger.json',runtime_config_path=io.BASE+'/claim_runtime_config.json',out=io.BASE+'/claims',dest=io.BASE+'/independent_audit.json')
