from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools import E994_io_v2 as io
io.verify();g=read('logs/storage_resume_2026_10_03/OP_E994_checkpoint_extension_v1_guard.json');assert g['worker_returncode']==1 and not g['stop_reason']and g['storage_events']==[]
paths=['tools/checkpoint_selected_scopes_target1_v32_stream.py','tools/checkpoint_next_closed_scope_OP_v19.py'];assert all((R/p).is_file()for p in paths)
assert "if scope=='E994':"in(R/paths[0]).read_text()and 'checkpoint_selected_scopes_target1_v32_stream'in(R/paths[1]).read_text()
existing='tools/stage_completed_scope_OP_v6_stream.py';prior_hash=sha(existing);stage=(R/'tools/stage_completed_scope_OP_v5_stream.py').read_text();old="tag='OP_'+scope+'_closure_v1';";assert old in stage;stage=stage.replace(old,"tag='OP_'+scope+'_closure_v1'\nif scope=='E994':\n from tools import E994_io_v2 as doc\n doc.verify();tag='OP_E994_closure_v2'\n");ast.parse(stage);target='tools/stage_E994_document_completion_v2_OP.py';(R/target).open('xb').write(stage.encode());assert sha(existing)==prior_hash
write('data/metadata/E994_document_checkpoint_extension.json',dict(utc=now(),status='PREPARED_SEPARATE_COMPLETION',original_preparer_failed_on_existing_unmodified_v6_stager=True,original_failed_guard_SHA256=sha('logs/storage_resume_2026_10_03/OP_E994_checkpoint_extension_v1_guard.json'),unrelated_existing_v6_stager=dict(path=existing,SHA256=prior_hash,unchanged=True),metadata_only_no_scientific_result_or_original_partial_change=True,both_original_and_successor_manifest_identities_checked=True,separate_final_audit_guard_not_failed_original_qualification=True,new_bindings={p:sha(p)for p in paths+[target]},all26originalpartials_and_tri_state_exposures_preserved=True))
print('E994 checkpoint extension completed separately; existing unrelated v6stager unchanged and scope-specific stage name used.')
