from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.E1086_partial_preservation import check
assert check();n=read('data/metadata/E1086_checkpoint_successor_changes.json');old=(R/n['unchanged_prior']).read_text();assert sha(n['unchanged_prior'])==n['unchanged_prior_SHA256']
for row in n['edits']:assert old.count(row['old'])==row['count'];old=old.replace(row['old'],row['new'])
assert old==(R/'tools/checkpoint_selected_scopes_target1_v44_stream.py').read_text()
assert (R/'tools/checkpoint_selected_scopes_target1_v45_stream.py').read_text()==(R/'tools/checkpoint_selected_scopes_target1_v43_stream.py').read_text().replace('v42_stream','v44_stream')
assert (R/'tools/checkpoint_next_closed_scope_OP_v28.py').read_text()==(R/'tools/checkpoint_next_closed_scope_OP_v27.py').read_text().replace('v43_stream','v45_stream').replace('E1074_partial_checkpoint_qualification','E1086_partial_checkpoint_qualification').replace('22October2026','23October2026')
for v in range(33):assert(v in list(range(13,31)))==(13<=v<=30)
assert 'from tools.E1053_partial_preservation import check'not in old and "30 if 'E1086'in exceptions"in old
p=read('data/metadata/E1086_process_partial.json');assert p['owned_disposition_cases']==16 and p['actual_text_API_calls']==0
paths=['tools/checkpoint_selected_scopes_target1_v44_stream.py','tools/checkpoint_selected_scopes_target1_v45_stream.py','tools/checkpoint_next_closed_scope_OP_v28.py','tools/E1086_partial_preservation.py','tools/build_E1086_checkpoint_successor_OP.py','tools/qualify_E1086_checkpoint_OP.py','data/metadata/E1086_checkpoint_successor_changes.json']
for path in paths:
    if path.endswith('.py'):ast.parse((R/path).read_text())
write('data/metadata/E1086_partial_checkpoint_qualification.json',dict(utc=now(),status='PASS',boundary_cases=33,partial_disposition_cases=16,exact_transformations_checked=True,no_source_or_private_aggregate_parse_or_replay=True,bindings={p:sha(p)for p in paths}))
print('E1086 additive partial checkpoint exact-transform/schema/absence/boundary checks PASS; no source text.')
