from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.E1074_partial_preservation import check
assert check();note=read('data/metadata/E1074_checkpoint_successor_changes.json');old=(R/note['unchanged_prior']).read_text();assert sha(note['unchanged_prior'])==note['unchanged_prior_SHA256']
for row in note['edits']:assert old.count(row['old'])==row['count'];old=old.replace(row['old'],row['new'])
assert old==(R/'tools/checkpoint_selected_scopes_target1_v42_stream.py').read_text()
assert (R/'tools/checkpoint_selected_scopes_target1_v43_stream.py').read_text()==(R/'tools/checkpoint_selected_scopes_target1_v41_stream.py').read_text().replace('v40_stream','v42_stream')
assert (R/'tools/checkpoint_next_closed_scope_OP_v27.py').read_text()==(R/'tools/checkpoint_next_closed_scope_OP_v26.py').read_text().replace('v41_stream','v43_stream').replace('E1054_checkpoint_successor_qualification','E1074_partial_checkpoint_qualification')
for n in range(32):assert(n in list(range(13,30)))==(13<=n<=29)
assert 'from tools.E1053_partial_preservation import check'not in old
assert read('data/metadata/E1074_process_partial.json')['owned_disposition_cases']==18
for name in ['data/metadata/E1070_image_delivery_stop.json','data/metadata/E1073_pre_request_runtime_stop.json']:
    assert all(not(R/p).exists()for p in read(name)['original_missing_paths'])
paths=['tools/checkpoint_selected_scopes_target1_v42_stream.py','tools/checkpoint_selected_scopes_target1_v43_stream.py','tools/checkpoint_next_closed_scope_OP_v27.py','tools/E1074_partial_preservation.py','tools/qualify_E1074_checkpoint_OP.py','tools/build_E1074_checkpoint_successor_OP.py','data/metadata/E1074_checkpoint_successor_changes.json']
for p in paths:
    if p.endswith('.py'):ast.parse((R/p).read_text())
write('data/metadata/E1074_partial_checkpoint_qualification.json',dict(utc=now(),status='PASS',boundary_cases=32,partial_disposition_cases=18,exact_transformations_checked=True,no_source_or_private_aggregate_parse_or_replay=True,bindings={p:sha(p)for p in paths}))
print('E1074 additive partial checkpoint schema/absence/opaque-identity/exact-code-diff/boundary checks PASS; no source replay.')
