"""Add the evidenced E952 original partial; preserve prior checkpoint implementations."""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
p=R/'tools/checkpoint_selected_scopes_target1_v15_stream.py';s=p.read_text('utf8')
s=s.replace('[13,14,15,16,17]','[13,14,15,16,17,18]')
s=s.replace("['E870','E872','E884','E899','E917']","['E870','E872','E884','E899','E917','E952']")
s=s.replace("'E917':'PARTIAL_FINAL_SERIALIZATION'","'E917':'PARTIAL_FINAL_SERIALIZATION','E952':'PARTIAL_OUTER_CONFIG_COLLISION'")
needle="  if scope=='E899':\n"
insert="  if scope=='E952':\n   assert scope not in exceptions;exceptions[scope]=a['P0'];assert a['additional_original_P0_partial']and a['all_owned_children_ended']and a['original_final_not_backfilled_or_rerun'];assert a['actual_window_controllers_started']==a['actual_window_actors_started']==a['actual_claim_actors_started']==0;assert all(not(R/p).exists()for p in a['original_missing_paths'])\n"
assert s.count(needle)==1;s=s.replace(needle,insert+needle)
s=s.replace("'OP_E917_closure_v1' if scope=='E917' else","'OP_E917_closure_v1' if scope=='E917' else 'OP_E952_closure_v1' if scope=='E952' else")
needle=" if 'E899'in exceptions:\n"
insert=" if 'E952'in exceptions:\n  saved=read('data/metadata/E952_process_partial.json');assert saved['P0']=='PARTIAL_OUTER_CONFIG_COLLISION'and saved['prediction_pass']is None and saved['all_owned_children_ended']and saved['original_final_not_backfilled_or_rerun'];assert all(not(R/p).exists()for p in saved['original_missing_paths']);failed=read('logs/storage_resume_2026_10_03/OP_E952_window_v1_guard.json');assert failed['worker_returncode']==1 and not failed['storage_events']and not failed['stop_reason']\n"
assert s.count(needle)==1;s=s.replace(needle,insert+needle)
s=s.replace("assert partial_count==17 and","assert partial_count==(18 if 'E952'in exceptions else 17) and")
s=s.replace('+E917finalserialization).','+E917finalserialization+E952outercollision-if-present).')
(R/'tools/checkpoint_selected_scopes_target1_v16_stream.py').open('x',encoding='utf8').write(s)
p=R/'tools/checkpoint_next_closed_scope_OP_v2.py';s=p.read_text('utf8').replace('target1_v15_stream','target1_v16_stream').replace('helper v15 keeps','helper v16 keeps').replace('17originalP0partials','18originalP0partials')
(R/'tools/checkpoint_next_closed_scope_OP_v3.py').open('x',encoding='utf8').write(s)
import ast
ast.parse(s);ast.parse((R/'tools/checkpoint_selected_scopes_target1_v16_stream.py').read_text('utf8'))
print('New checkpoint helpers parse; old versions preserved; E952 partial has explicit receipts and absence checks.')
