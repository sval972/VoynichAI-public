from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
s=(R/'tools/checkpoint_selected_scopes_target1_v29_stream.py').read_text(encoding='utf8')
s=s.replace(" if scope=='E978':return []", " if scope=='E988':return read('data/metadata/E988_preserved_runtime_snapshot.json')['selected_files']\n if scope=='E978':return []")
s=s.replace("  if selected_scope=='E987':", "  if selected_scope=='E988':local_only.update(read('data/metadata/E988_process_partial.json')['local_input_hash_bindings'])\n  if selected_scope=='E989':local_only.update(read('data/metadata/E989_local_numerical_note.json')['bindings']);local_only.update(read('data/metadata/E989_preregistration.json')['local_input_hash_bindings'])\n  if selected_scope=='E987':")
s=s.replace("[13,14,15,16,17,18,19,20,21,22,23,24,25]","[13,14,15,16,17,18,19,20,21,22,23,24,25,26]")
s=s.replace("'E967','E968','E976','E978','E981','E983']", "'E967','E968','E976','E978','E981','E983','E988']")
s=s.replace("'E983':'PARTIAL_POST_SOURCE_CLOSURE_UNSUPPORTED_NONPASS'", "'E988':'PARTIAL_PRE_SOURCE_FREEZE_ARCHIVED_SYNTAX','E983':'PARTIAL_POST_SOURCE_CLOSURE_UNSUPPORTED_NONPASS'")
needle="  if scope=='E983':";assert s.count(needle)==1
s=s.replace(needle,"  if scope=='E988':\n   assert scope not in exceptions and a['additional_original_P0_partial']and a['actual_source_controllers_started']==a['actual_source_actors_started']==a['actual_cached_input_UTF8_decodes']==0 and a['all_owned_children_ended']and a['original_final_not_backfilled_or_rerun']and a['original_code_freeze_ABSENT'];exceptions[scope]=a['P0'];assert all(not(R/p).exists()for p in a['original_missing_paths'])\n"+needle)
s=s.replace("[('OP_E978_partial_closure_v1' if scope=='E978'", "[('OP_E988_partial_closure_v1' if scope=='E988' else 'OP_E978_partial_closure_v1' if scope=='E978'")
s=s.replace("('OP_E983_partial_closure_v1'if scope=='E983'", "('OP_E988_partial_closure_v1'if scope=='E988'else 'OP_E983_partial_closure_v1'if scope=='E983'")
needle=" if 'E983'in exceptions:";assert s.count(needle)==1
s=s.replace(needle," if 'E988'in exceptions:\n  a=read('data/metadata/E988_process_partial.json');assert a['P0']=='PARTIAL_PRE_SOURCE_FREEZE_ARCHIVED_SYNTAX'and a['actual_source_controllers_started']==a['actual_source_actors_started']==a['actual_cached_input_UTF8_decodes']==0 and a['all_owned_children_ended']and a['original_code_freeze_ABSENT'];assert all(not(R/p).exists()for p in a['original_missing_paths']);assert(R/'results/E988/v1/final_config.json').is_file()\n"+needle)
s=s.replace("partial_count==(25 if 'E983'in exceptions", "partial_count==(26 if 'E988'in exceptions else 25 if 'E983'in exceptions")
s=s.replace('+E983unsupported-closure-if-present).','+E983unsupported-closure-if-present+E988archived-syntax-freeze-if-present).')
ast.parse(s);(R/'tools/checkpoint_selected_scopes_target1_v30_stream.py').open('x',encoding='utf8',newline='\n').write(s)
s=(R/'tools/checkpoint_next_closed_scope_OP_v16.py').read_text(encoding='utf8').replace('checkpoint_selected_scopes_target1_v29_stream','checkpoint_selected_scopes_target1_v30_stream').replace("s=s.replace('helperv25'", "s=s.replace('helperv29','helperv30',1).replace('helperv25'")
s=s.replace("p.write_bytes(s.encode())", "p.write_bytes(s.encode())\npartials=read(f'logs/resume_20261019_checkpoint_{number}.json')['total_original_P0_partial_scopes']")
s=s.replace('{count}closed scopes/25originalP0partials','{count}closed scopes/{partials}originalP0partials')
ast.parse(s);(R/'tools/checkpoint_next_closed_scope_OP_v17.py').open('x',encoding='utf8',newline='\n').write(s)
write('data/metadata/E988_checkpoint_helper_note.json',dict(utc=now(),old_core_SHA256=sha('tools/checkpoint_selected_scopes_target1_v29_stream.py'),new_core_SHA256=sha('tools/checkpoint_selected_scopes_target1_v30_stream.py'),new_wrapper_SHA256=sha('tools/checkpoint_next_closed_scope_OP_v17.py'),E988_original_freeze_partial_and_all_absences_protected=True,E988_precreated_final_config_EXISTS_preserved=True,source_free_original_failure_runtime_from_qualified_snapshot_not_missing_freeze=True,earlier25partials_preserved_new_total26=True,future_selected_E989_numerical_files_fresh_byte_hash_only_no_semantic_view=True,no_actual_source_or_native_body_read=True))
print('Checkpoint v30 protects E988 original freeze partial/absences; runtime from preserved qualification, not invented freeze.')
