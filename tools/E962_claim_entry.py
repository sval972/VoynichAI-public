from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E962_io as io
from tools.E962_ledger_assembly import assemble
from tools.E962_claims_A import check as A
from tools.E962_claims_B import check as B
def actual_paths():return dict(window_audit_path=io.BASE+'/window_audit.json',reading_intent_path=io.BASE+'/reading/intent.json',reading_return_path=io.BASE+'/reading/return.json',decisions_path='data/metadata/E962_human_decisions.json',ledger_path=io.BASE+'/human_claim_ledger.json',runtime_config_path=io.BASE+'/claim_runtime_config.json',out=io.BASE+'/claims',dest=io.BASE+'/independent_audit.json')
def prepare(static,synthetic=False):
 c=io.read(static);assert set(c)==set(actual_paths())and all(type(v)is str for v in c.values())
 if synthetic:assert all(io.local(p).is_relative_to(R/(io.BASE+'/qualification'))for p in [static,*c.values()])
 else:io.permit();assert static==io.BASE+'/claim_entry_config.json'and c==actual_paths()
 assert all(not io.local(c[k]).exists()for k in ['ledger_path','runtime_config_path','out','dest']);a=io.read(c['window_audit_path']);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['window_ready']and a['all_owned_children_ended'];frames={r['role']:io.read(r['result'])['result']for r in a['actors']};paths={r['role']:r['result']for r in a['actors']}
 for p,h in a['bindings'].items():
  if synthetic:assert io.local(p).is_relative_to(R/(io.BASE+'/qualification'))
  assert io.sha(p)==h,p
 i=io.read(c['reading_intent_path']);v=io.read(c['reading_return_path']);assert v['status']=='COMPLETE_WINDOW'and v['original_once']is True and i['one_common_window']is True and i['original_once']is True and v['intent_SHA256']==io.sha(c['reading_intent_path'])and v['projection_SHA256']==i['projection_SHA256']==io.sha(i['projection_path'])and i['window_audit_SHA256']==io.sha(c['window_audit_path'])and v['projection_scalars']==i['projection_scalars']and v['source_window_scalars']==i['source_window_scalars']
 if synthetic:assert io.local(i['projection_path']).is_relative_to(R/(io.BASE+'/qualification'))
 ledger=assemble(io.read(c['decisions_path']),frames,io.sha(c['reading_return_path']));assert A(ledger,frames)==B(ledger,frames);io.write(c['ledger_path'],ledger);io.write(c['runtime_config_path'],dict(window_audit_path=c['window_audit_path'],window_audit_SHA256=io.sha(c['window_audit_path']),reading_intent_path=c['reading_intent_path'],reading_return_path=c['reading_return_path'],reading_return_SHA256=io.sha(c['reading_return_path']),frame_paths=paths,ledger_path=c['ledger_path']));return c
