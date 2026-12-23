from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E912_io as io
from tools.E912_process import verify_drive
from tools.E912_audit import audit
io.permit();io.guard('OP_E912_pipeline_v1');v=verify_drive(io.BASE+'/run','actual4');f=io.read(io.FREEZE)
paths=set(f['bindings'])|{io.FREEZE,io.REG,io.BASE+'/launch_permit.json'}
paths.update(p.relative_to(R).as_posix()for p in io.local(io.BASE+'/run').rglob('*')if p.is_file())
for tag in ['OP_E912_freeze_v1','OP_E912_launch_gate_v1','OP_E912_pipeline_v1']:
 paths.update('logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json'])
common=dict(utc=io.now(),bindings={p:io.sha(p)for p in sorted(paths)},all_owned_children_ended=True,
 no_real_source_historical_native_or_model_access=True,H012_real_writing_untested=True,original_final_once=True)
if not v['ready']:
 a=dict(**common,P0='PARTIAL_REQUIRED_STAGE_OR_DEADLINE',P1='UNASSESSED',prediction_pass=None,analysis=None,process=v,
  original_missing_receipts=[io.BASE+'/run/'+r+'/'+p for r in ['A','B']for p in ['start.json','scores.bin','graph_SHA256.bin','result.json']if not io.local(io.BASE+'/run/'+r+'/'+p).exists()])
else:
 args=[io.local(io.BASE+'/run/'+r+'/'+p).read_bytes()for p in ['scores.bin','graph_SHA256.bin']for r in ['A','B']]
 A,B=[io.read(io.BASE+'/run/'+r+'/result.json')for r in ['A','B']]
 analysis=audit(*args,A,B,4)
 a=dict(**common,P0='PASS_SCOPED_PROVENANCE',P1='ENDPOINT_BOUND_SHORTCUT_FAILS_IN_ALL_FIXED_CONDITIONS'if analysis['primary_prediction_pass']else'PREDICTION_NOT_SUPPORTED_IN_ALL_FIXED_CONDITIONS',
  prediction_pass=analysis['primary_prediction_pass'],analysis=analysis,witnesses=B['witnesses'],process=v,
  independently_equal_score_values=65536*4,independently_equal_per_mask_graph_fingerprints=65536,
  direct_reference_reconstructed_counterexamples_and_maximum_witnesses=True)
io.write(io.BASE+'/independent_audit.json',a)
print('E912 original independent final retained; no source values accessed.')
