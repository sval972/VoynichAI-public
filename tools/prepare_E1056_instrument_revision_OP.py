from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
old=(R/'tools/E1056_owned_PDFs.py').read_text(encoding='utf8');new=old.replace("objects[6]=leaf", "objects[6]=leaf[:-2]+b' /Limits ['+(keys[0]if keys else b'(A)')+b' '+(keys[-1]if keys else b'(A)')+b'] >>'")
(R/'tools/E1056_owned_PDFs_v2.py').open('x',encoding='utf8',newline='\n').write(new)
paths=['experiments/E1056_PREQUALIFICATION_METADATA_API_ADDENDUM.md','tools/E1056_directory_B.py','tools/E1056_directory_B_v2.py','tools/E1056_owned_PDFs.py','tools/E1056_owned_PDFs_v2.py','data/metadata/E1056_owned_engine_probe.json']
assert not(R/'data/metadata/E1056_qualification.json').exists()and not(R/'results/E1056/v1/run').exists()
write('data/metadata/E1056_prequalification_instrument_revision.json',dict(utc=now(),status='PROSPECTIVE_BEFORE_FORMAL_QUALIFICATION_FREEZE_OR_SOURCE',actual_source_parses=0,original_high_level_MuPDF_API_incomplete_on_nested_owned_tree=True,original_probe_and_implementations_retained=True,active_B='tools/E1056_directory_B_v2.py',same_engine_version=True,source_criteria_caps_and_role_unchanged=True,bindings={p:sha(p)for p in paths}))
print('E1056 prospective complete metadata instrument revision recorded; no source parse or criterion change.')
