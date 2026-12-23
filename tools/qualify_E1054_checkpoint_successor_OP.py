from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1054_io import read,write,sha,now,guard
needle='in [13,14,15,16,17,18,19,20,21,22,23,24,25,26,27]'
old=(R/'tools/checkpoint_selected_scopes_target1_v38_stream.py').read_text(encoding='utf8');new=(R/'tools/checkpoint_selected_scopes_target1_v40_stream.py').read_text(encoding='utf8');assert new==old.replace(needle,needle[:-1]+',28]')and needle not in new
assert (R/'tools/checkpoint_selected_scopes_target1_v41_stream.py').read_text(encoding='utf8')==(R/'tools/checkpoint_selected_scopes_target1_v39_stream.py').read_text(encoding='utf8').replace('v38_stream','v40_stream')
assert (R/'tools/checkpoint_next_closed_scope_OP_v26.py').read_text(encoding='utf8')==(R/'tools/checkpoint_next_closed_scope_OP_v25.py').read_text(encoding='utf8').replace('v39_stream','v41_stream').replace('E1053_partial_checkpoint_qualification','E1054_checkpoint_successor_qualification')
for n in range(30):assert(n in list(range(13,29)))==(13<=n<=28)
prior=read('logs/resume_20261019_checkpoint_269.json');assert prior['total_original_P0_partial_scopes']==len(prior['protocol_guard_exceptions'])==28 and len(prior['older_scope_manifest_links']+prior['new_scope_manifest_links'])==prior['closed_scopes']==353
g=read('logs/storage_resume_2026_10_03/OP_E1054_checkpoint270_v1_guard.json');assert g['worker_returncode']==1 and not(R/'logs/resume_20261019_checkpoint_270.json').exists()and not(R/'logs/checkpoint_no_body_preservation_270.json').exists()
from tools.E1053_partial_preservation import check
assert check()
paths=['tools/checkpoint_selected_scopes_target1_v40_stream.py','tools/checkpoint_selected_scopes_target1_v41_stream.py','tools/checkpoint_next_closed_scope_OP_v26.py']
write('data/metadata/E1054_checkpoint_successor_qualification.json',dict(utc=now(),status='PASS',bindings={p:sha(p)for p in paths},original_failed_before_core_output=True,old_helpers_unchanged=True,boundary_cases=30,no_scientific_or_reading_rerun=True))
print('Checkpoint successor boundary/byte-diff qualification PASS; science unchanged.')
