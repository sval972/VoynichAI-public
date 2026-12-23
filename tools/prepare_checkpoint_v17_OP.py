from pathlib import Path
import ast
R=Path(__file__).resolve().parents[1]
s=(R/'tools/checkpoint_selected_scopes_target1_v16_stream.py').read_text('utf8')
s=s.replace('[13,14,15,16,17,18]','[13,14,15,16,17,18,19]')
s=s.replace("['E870','E872','E884','E899','E917','E952']","['E870','E872','E884','E899','E917','E952','E954']")
s=s.replace("'E952':'PARTIAL_OUTER_CONFIG_COLLISION'","'E952':'PARTIAL_OUTER_CONFIG_COLLISION','E954':'PARTIAL_PRE_SOURCE_LAUNCH_MISINVOCATION'")
needle="  if scope=='E899':\n";insert="  if scope=='E954':\n   assert scope not in exceptions;exceptions[scope]=a['P0'];assert a['additional_original_P0_partial']and a['all_owned_children_ended']and a['original_final_not_backfilled_or_rerun'];assert a['registered_authorization_helpers_started']==a['actual_managed_queries_started']==a['actual_scientific_controllers_started']==a['actual_scientific_actors_started']==0;assert a['operator_wrong_worker_started']==1;assert all(not(R/p).exists()for p in a['original_missing_paths'])\n";assert s.count(needle)==1;s=s.replace(needle,insert+needle)
s=s.replace("'OP_E952_closure_v1' if scope=='E952' else","'OP_E952_closure_v1' if scope=='E952' else 'OP_E954_closure_v1' if scope=='E954' else")
needle=" if 'E899'in exceptions:\n";insert=" if 'E954'in exceptions:\n  saved=read('data/metadata/E954_process_partial.json');assert saved['P0']=='PARTIAL_PRE_SOURCE_LAUNCH_MISINVOCATION'and saved['prediction_pass']is None and saved['all_owned_children_ended']and saved['original_final_not_backfilled_or_rerun'];assert saved['actual_managed_queries_started']==0;assert all(not(R/p).exists()for p in saved['original_missing_paths']);failed=read('logs/storage_resume_2026_10_03/OP_E954_authorize_call_v1_guard.json');assert failed['worker_returncode']==1 and failed['script']=='tools/run_with_storage_base_guard_v4.py'and not failed['storage_events']and not failed['stop_reason']\n";assert s.count(needle)==1;s=s.replace(needle,insert+needle)
s=s.replace("(18 if 'E952'in exceptions else 17)","(19 if 'E954'in exceptions else 18 if 'E952'in exceptions else 17)")
s=s.replace('+E952outercollision-if-present).','+E952outercollision-if-present+E954misinvocation-if-present).');ast.parse(s);(R/'tools/checkpoint_selected_scopes_target1_v17_stream.py').open('x',encoding='utf8').write(s)
s=(R/'tools/checkpoint_next_closed_scope_OP_v3.py').read_text('utf8').replace('target1_v16_stream','target1_v17_stream').replace('helper v16 keeps','helper v17 keeps').replace('18originalP0partials','19originalP0partials');ast.parse(s);(R/'tools/checkpoint_next_closed_scope_OP_v4.py').open('x',encoding='utf8').write(s)
print('New checkpoint version preserves and verifies E954 wrong-script original partial; prior helpers unchanged.')
