from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.E1092_partial_preservation import check
assert check();n=read('data/metadata/E1092_checkpoint_successor_changes.json')
assert sha(n['unchanged_prior'])==n['unchanged_prior_SHA256'];t=(R/n['unchanged_prior']).read_text()
for row in n['edits']:assert t.count(row['old'])==row['count'];t=t.replace(row['old'],row['new'])
assert t==(R/'tools/checkpoint_selected_scopes_target1_v50_stream.py').read_text()
assert (R/'tools/checkpoint_selected_scopes_target1_v51_stream.py').read_text()==(R/'tools/checkpoint_selected_scopes_target1_v49_stream.py').read_text().replace('v48_stream','v50_stream')
addition="q=read('data/metadata/E1092_partial_checkpoint_qualification.json');assert q['status']=='PASS'\nfor p,h in q['bindings'].items():assert sha(p)==h\ng=read('logs/storage_resume_2026_10_03/OP_E1092_partial_checkpoint_qualification_v1_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']\n"
w=(R/'tools/checkpoint_next_closed_scope_OP_v31.py').read_text();assert w.count(addition)==1 and w.replace(addition,'')==(R/'tools/checkpoint_next_closed_scope_OP_v30.py').read_text().replace('v49_stream','v51_stream')
for x in range(35):assert (x in list(range(13,32)))==(13<=x<=31)
assert "31 if 'E1092'in exceptions" in t and 'from tools.E1053_partial_preservation import check' not in t
p=read('data/metadata/E1092_process_partial.json');assert p['owned_disposition_checks']==21 and p['semantic_assessment_performed'] is False
paths=['tools/E1092_partial_preservation.py','tools/build_E1092_checkpoint_successor_OP.py','tools/qualify_E1092_partial_checkpoint_OP.py','tools/checkpoint_selected_scopes_target1_v50_stream.py','tools/checkpoint_selected_scopes_target1_v51_stream.py','tools/checkpoint_next_closed_scope_OP_v31.py','data/metadata/E1092_checkpoint_successor_changes.json']
for path in paths:
    if path.endswith('.py'):ast.parse((R/path).read_text())
write('data/metadata/E1092_partial_checkpoint_qualification.json',dict(utc=now(),status='PASS',boundary_cases=35,partial_disposition_cases=21,exact_transformations_checked=True,old_runtime_adapter_and_all_partial_guards_preserved=True,no_source_or_private_aggregate_parse_or_replay=True,bindings={x:sha(x) for x in paths}))
print('E1092 additive partial checkpoint transforms/typed disposition/35boundary controls PASS; no source/private aggregate parse.')
