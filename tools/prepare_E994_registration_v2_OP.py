from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
g=read('logs/storage_resume_2026_10_03/OP_E994_registration_v1_guard.json');assert g['worker_returncode']==1 and not g['stop_reason']and g['storage_events']==[]
assert not(R/'data/metadata/E994_preregistration.json').exists()and not(R/'logs/project_state_archives/PROJECT_STATE_pre_E994_registration_20261022.md').exists()and not(R/'papers/component_cipher_controls/v0.17').exists()
spec=(R/'tools/E994_claim_specs.py').read_text();assert spec.count('==40')==2;working=spec.replace('==40','==34');ast.parse(working);(R/'tools/E994_claim_specs_v2.py').open('xb').write(working.encode())
text=(R/'tools/register_E994.py').read_text().replace('from tools.E994_claim_specs import','from tools.E994_claim_specs_v2 import').replace('plus40source-bound','plus34source-bound').replace('add40source-bound','add34source-bound').replace('forty selected','thirty-four selected')
text=text.replace("proto='experiments/E994_INTERNAL", "edition_paths=['tools/E994_claim_specs_v2.py','tools/register_E994_v2.py','tools/prepare_E994_registration_v2_OP.py','experiments/E994_REGISTRATION_CORRECTION_NOTE.md','data/metadata/E994_registration_preparation_v2.json','logs/storage_resume_2026_10_03/OP_E994_registration_v1_guard.json','logs/storage_resume_2026_10_03/OP_E994_registration_v1.log']\nproto='experiments/E994_INTERNAL")
text=text.replace("no_new_empirical_experiment=True,", "no_new_empirical_experiment=True,registration_edition=2,original_failed_registration_not_reexecuted=True,shared_planned_metadata_produced_only_by_separate_v2=True,")
text=text.replace("for p in sorted(set(paths))", "for p in sorted(set(paths+edition_paths))")
text=text.replace('plus40source-bound new claims','plus34source-bound new claims');ast.parse(text);(R/'tools/register_E994_v2.py').open('xb').write(text.encode())
write('data/metadata/E994_registration_preparation_v2.json',dict(utc=now(),original_registration_guard_SHA256=sha('logs/storage_resume_2026_10_03/OP_E994_registration_v1_guard.json'),original_registration_metadata_absent_at_failure=True,no_original_index_write_or_paper_or_selected_source_read=True,new_claim_count=34,all_original_34claim_definitions_unchanged=True,only_specs_count_assertion_corrected=True,original_and_working_code_bindings={p:sha(p)for p in ['tools/E994_claim_specs.py','tools/E994_claim_specs_v2.py','tools/register_E994.py','tools/register_E994_v2.py']}))
print('E994 separate v2pre-registration prepared; original count-assertion failure and files retained unchanged.')
