"""Additive conservative annotation decision; no original observation changes."""
from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E841_io as io
from tools.decide_E841 import decide
from tools.E841_source_identity import verify_prior
io.verify();reg=io.read('data/metadata/E841_preregistration.json');folder=io.BASE+'/observations'
assert not io.local(folder+'/instruction_decision.json').exists() and not io.local(io.BASE+'/independent_audit.json').exists()
g=io.read('logs/storage_resume_2026_10_03/OP_E841_decision_v1_guard.json');assert g['worker_returncode']==1 and not g['stop_reason'] and not g['storage_events']
obs=[io.read(x.relative_to(R).as_posix()) for x in sorted(io.local(folder).glob('*_observation.json'))]
v=io.read(folder+'/decision_input_v2.json');assert v['instruction_fields']['EVENT_DEFINITION'] is None and v['instruction_fields']['SELECTION_POLICY'] is None
out=decide(obs,v['instruction_fields'],False,verify_prior(R,reg));assert out['P1']=='METHOD_RECORDS_PARTIAL_OR_UNKNOWN' and out['P2']=='FIXED_WINDOW_READING_ONLY'
io.write(folder+'/instruction_decision.json',dict(utc=io.now(),**out,additive_conservative_input_version=2,original_annotation_encoding_defect_preserved=True,source_images_and_original_observations_unchanged=True,no_gate_repair=True))
print(out['P1'],out['P2'])
