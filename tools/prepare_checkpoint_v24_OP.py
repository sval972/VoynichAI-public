from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
s=(R/'tools/checkpoint_selected_scopes_target1_v23_stream.py').read_bytes().decode()
s=s.replace('[13,14,15,16,17,18,19,20,21,22]','[13,14,15,16,17,18,19,20,21,22,23]').replace("'E954','E967','E968','E976']","'E954','E967','E968','E976','E978']").replace("'E976':'PARTIAL_CLAIM_ASSEMBLY_AMBIGUOUS_LITERAL'","'E976':'PARTIAL_CLAIM_ASSEMBLY_AMBIGUOUS_LITERAL','E978':'PARTIAL_PRE_SOURCE_FREEZE_BUILTIN_RUNTIME'")
at=s.index("  if scope=='E976':")
s=s[:at]+'''  if scope=='E978':
   assert scope not in exceptions and a['additional_original_P0_partial'] and a['actual_GET_calls_started']==a['actual_request_workers_started']==a['actual_metadata_actors_started']==0 and a['all_owned_children_ended'] and a['original_final_not_backfilled_or_rerun'] and a['original_code_freeze_ABSENT'];exceptions[scope]=a['P0'];assert all(not(R/p).exists()for p in a['original_missing_paths'])
'''+s[at:]
start=s.index('  for f in read(');end=s.index("['runtime_files']:",start)+len("['runtime_files']")
s=s[:start]+s[start:end].replace('  for f in read(',"  for f in ([] if scope=='E978' else read(")+')'+s[end:]
s=s.replace("('OP_E976_partial_closure_v1' if scope=='E976' else","('OP_E978_partial_closure_v1' if scope=='E978' else 'OP_E976_partial_closure_v1' if scope=='E976' else").replace("('OP_E976_partial_closure_v1'if scope=='E976'else","('OP_E978_partial_closure_v1'if scope=='E978'else 'OP_E976_partial_closure_v1'if scope=='E976'else")
at=s.index(" if 'E976'in exceptions:")
s=s[:at]+''' if 'E978'in exceptions:
  a=read('data/metadata/E978_process_partial.json');assert a['P0']=='PARTIAL_PRE_SOURCE_FREEZE_BUILTIN_RUNTIME' and a['actual_GET_calls_started']==a['actual_request_workers_started']==a['actual_metadata_actors_started']==0 and a['all_owned_children_ended'] and a['original_final_not_backfilled_or_rerun'] and a['original_code_freeze_ABSENT'];assert all(not(R/p).exists()for p in a['original_missing_paths'])
'''+s[at:]
s=s.replace("partial_count==(22 if 'E976'in exceptions","partial_count==(23 if 'E978'in exceptions else 22 if 'E976'in exceptions").replace('E976claim-assembly-if-present)','E976claim-assembly-if-present+E978pre-source-freeze-if-present)')
ast.parse(s);(R/'tools/checkpoint_selected_scopes_target1_v24_stream.py').open('xb').write(s.encode())
s=(R/'tools/checkpoint_next_closed_scope_OP_v10.py').read_bytes().decode().replace('checkpoint_selected_scopes_target1_v23_stream','checkpoint_selected_scopes_target1_v24_stream').replace('helper v23 keeps','helper v24 keeps').replace('22originalP0partials plus','23originalP0partials plus');ast.parse(s);(R/'tools/checkpoint_next_closed_scope_OP_v11.py').open('xb').write(s.encode())
s=(R/'tools/stage_E976_partial_OP.py').read_bytes().decode().replace('E976','E978');ast.parse(s);(R/'tools/stage_E978_partial_OP.py').open('xb').write(s.encode())
write('data/metadata/OP_checkpoint_v24_preparation.json',dict(utc=now(),prior_core_SHA256=sha('tools/checkpoint_selected_scopes_target1_v23_stream.py'),new_core_SHA256=sha('tools/checkpoint_selected_scopes_target1_v24_stream.py'),new_wrapper_SHA256=sha('tools/checkpoint_next_closed_scope_OP_v11.py'),all_prior_checks_preserved=True,E978_23rd_original_partial_and_absences_protected=True,original_freeze_missing_no_runtime_fingerprint_claim=True,no_source_or_final_backfill=True))
print('v24 adds E978 original pre-source freeze failure/absences; no invented runtime freeze or original final.')
