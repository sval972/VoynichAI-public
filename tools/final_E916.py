from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E916_io as io
from tools.E916_pipeline import verify
from tools.E916_reference import normalize
io.permit();io.guard('OP_E916_pipeline_v1');r=io.read(io.REG);inputs={k:v['path']for k,v in r['sources'].items()};v=verify(inputs,io.BASE+'/run')
f=io.read(io.FREEZE);paths=set(f['bindings'])|{io.REG,io.FREEZE,io.BASE+'/launch_permit.json'}
paths.update(p.relative_to(R).as_posix()for p in io.local(io.BASE+'/run').rglob('*')if p.is_file())
for tag in ['OP_E916_freeze_v1','OP_E916_launch_gate_v1','OP_E916_pipeline_v1']:paths.update('logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json'])
common=dict(utc=io.now(),bindings={p:io.sha(p)for p in sorted(paths)},all_owned_children_ended=True,process=v,
 local_derived_metadata_only_no_HTML_reparse_network_paper_or_native=True,separate_metadata_witnesses_not_independent_raw_sources=True)
if not v['ready']:a=dict(**common,P0='PARTIAL_REQUIRED_STAGE_OR_DEADLINE',P1='UNASSESSED',prediction_pass=None,analysis=None)
else:
 p,q=[io.read(io.BASE+'/run/'+k+'.json')for k in ['producer','reference']]
 agree=p['status']==q['status']and json.dumps(p['analysis'],sort_keys=True)==json.dumps(q['analysis'],sort_keys=True)
 if not agree:a=dict(**common,P0='NOT_READY_TECHNICAL_GATE',P1='INDEPENDENT_METADATA_DISAGREEMENT',prediction_pass=None,analysis=None)
 elif p['status']!='COMPLETE':a=dict(**common,P0='PASS_SCOPED_PROVENANCE',P1='NOT_READY_SOURCE_CONTRACT',prediction_pass=None,analysis=None)
 else:
  x=p['analysis'];assert x==normalize(io.read(inputs['reference']),'reference')and x['source_entity_SHA256']==r['original_HTML_SHA256']
  pred=x['named_prediction_pass'];assert type(pred)is bool
  a=dict(**common,P0='PASS_SCOPED_PROVENANCE',P1='METHODS_PAPER_LITERAL_POINTER_ONLY'if pred else'NO_UNAMBIGUOUS_ELIGIBLE_METHODS_POINTER',prediction_pass=pred,analysis=x)
io.write(io.BASE+'/independent_audit.json',a);print('E916 original independent local-witness final retained; no source text displayed.')
