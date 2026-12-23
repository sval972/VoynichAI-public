from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
reg=read('data/metadata/E1079_preregistration.json');s=read('data/metadata/E1079_input_spec.json');assert reg['primary_gate']=='ROOT_ID_EXACT_AND_WHOLE_ADDM10037_LABEL_MARKER'and s['root_shelfmark_number']=='10037'and s['primary_requires_exact_root_id']is True and s['marker_final_ASCII_alphanumeric_boundary']is True
assert not(R/'tools/E1079_projection_A.py').exists()and not(R/s['raw_root']).exists()
paths=['data/metadata/E1079_preregistration.json','data/metadata/E1079_input_spec.json','experiments/E1079_SEGAR_SUPPLIED_MANIFEST_METADATA_PROTOCOL.md','experiments/E1079_GATE_LABEL_CLARIFICATION.md','tools/register_E1079_OP.py','tools/note_E1079_gate_label_OP.py']
write('data/metadata/E1079_gate_label_clarification.json',dict(utc=now(),before_implementation_or_GET=True,original_descriptive_gate_label=reg['primary_gate'],intended_marker='Add MS10037',operative_number=s['root_shelfmark_number'],original_protocol_spec_and_preregistration_preserved=True,scientific_contract_or_prediction_changed=False,bindings={p:sha(p)for p in paths}))
print('E1079 descriptive gate-label typo clarified before code/GET; original bytes and actual protocol/spec/prediction unchanged.')
