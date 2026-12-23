from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
g=read('logs/storage_resume_2026_10_03/OP_E994_stage_preparation_v1_guard.json');assert g['worker_returncode']==1 and not g['stop_reason']and g['storage_events']==[]
assert not(R/'data/metadata/E994_stage_manifest.json').exists()and not(R/'data/metadata/E994_code_freeze.json').exists()and not(R/'papers/component_cipher_controls/v0.17').exists()
freeze=(R/'tools/freeze_E994_OP.py').read_text().replace('OP_E994_stage_preparation_v1','OP_E994_stage_preparation_v2')
freeze=freeze.replace("classification=classify(paths,R)","paths.update(['experiments/E994_STAGE_PREPARATION_CORRECTION_NOTE.md','logs/storage_resume_2026_10_03/OP_E994_stage_preparation_v1.log','logs/storage_resume_2026_10_03/OP_E994_stage_preparation_v1_guard.json'])\nclassification=classify(paths,R)")
ast.parse(freeze);(R/'tools/freeze_E994.py').open('xb').write(freeze.encode());qual=(R/'tools/qualify_E994_OP.py').read_bytes();(R/'tools/qualify_E994.py').open('xb').write(qual)
prep=(R/'tools/prepare_E994_stage_manifest_OP.py').read_text().replace('freeze_E994_OP.py','freeze_E994.py').replace('qualify_E994_OP.py','qualify_E994.py');ast.parse(prep);(R/'tools/prepare_E994_stage_manifest_OP_v2.py').open('xb').write(prep.encode())
closer=R/'tools/close_E994.py';old=closer.read_bytes();(R/'tmp/E994_close_pre_stage_preparation_v2.py').open('xb').write(old);closer.write_bytes(old.replace(b'OP_E994_stage_preparation_v1',b'OP_E994_stage_preparation_v2'))
write('data/metadata/E994_stage_mapping_correction.json',dict(utc=now(),original_failed_preparation_guard_SHA256=sha('logs/storage_resume_2026_10_03/OP_E994_stage_preparation_v1_guard.json'),manifest_absent_at_original_failure=True,no_freeze_or_paper_or_build_before_correction=True,expected_OP007_names_preserved=True,original_preparer_not_reexecuted=True,old_unexecuted_closer_archive='tmp/E994_close_pre_stage_preparation_v2.py',old_closer_SHA256=sha('tmp/E994_close_pre_stage_preparation_v2.py'),new_closer_SHA256=sha('tools/close_E994.py')))
print('E994 separate v2stage preparation uses required unchanged OP007filenames; original failure retained.')
