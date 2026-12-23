from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
s=(R/'tools/checkpoint_selected_scopes_target1_v22_stream.py').read_bytes().decode()
s=s.replace('[13,14,15,16,17,18,19,20,21]','[13,14,15,16,17,18,19,20,21,22]').replace("'E954','E967','E968']","'E954','E967','E968','E976']").replace("'E968':'PARTIAL_PRE_SOURCE_STAGE_ORDER_RACE'","'E968':'PARTIAL_PRE_SOURCE_STAGE_ORDER_RACE','E976':'PARTIAL_CLAIM_ASSEMBLY_AMBIGUOUS_LITERAL'")
at=s.index("  if scope=='E967':")
s=s[:at]+'''  if scope=='E976':
   assert scope not in exceptions and a['additional_original_P0_partial'] and a['actual_managed_source_opens']==1 and a['actual_window_actors_started']==2 and a['actual_claim_actors_started']==a['actual_claim_controllers_started']==0 and a['all_owned_children_ended'] and a['original_final_not_backfilled_or_rerun'];exceptions[scope]=a['P0'];assert all(not(R/p).exists()for p in a['original_missing_paths'])
'''+s[at:]
s=s.replace("('OP_E968_partial_closure_v1' if scope=='E968' else","('OP_E976_partial_closure_v1' if scope=='E976' else 'OP_E968_partial_closure_v1' if scope=='E968' else").replace("('OP_E968_partial_closure_v1'if scope=='E968'else","('OP_E976_partial_closure_v1'if scope=='E976'else 'OP_E968_partial_closure_v1'if scope=='E968'else")
at=s.index(" if 'E968'in exceptions:")
s=s[:at]+''' if 'E976'in exceptions:
  a=read('data/metadata/E976_process_partial.json');assert a['P0']=='PARTIAL_CLAIM_ASSEMBLY_AMBIGUOUS_LITERAL' and a['actual_managed_source_opens']==1 and a['actual_window_actors_started']==2 and a['actual_claim_actors_started']==a['actual_claim_controllers_started']==0 and a['all_owned_children_ended'] and a['original_final_not_backfilled_or_rerun'];assert all(not(R/p).exists()for p in a['original_missing_paths'])
'''+s[at:]
s=s.replace("partial_count==(21 if 'E968'in exceptions","partial_count==(22 if 'E976'in exceptions else 21 if 'E968'in exceptions")
s=s.replace("new_public_native_examples_observed=False","new_public_native_examples_observed=any(read(f'data/metadata/{scope}_exposure_log.json').get('public_native_or_protected_quarantine',False)for scope in scopes)")
s=s.replace('E967pre-source-release-parent-if-present)','E967pre-source-release-parent-if-present+E968authorization-order-if-present+E976claim-assembly-if-present)')
ast.parse(s);(R/'tools/checkpoint_selected_scopes_target1_v23_stream.py').open('xb').write(s.encode())
s=(R/'tools/checkpoint_next_closed_scope_OP_v9.py').read_bytes().decode().replace('checkpoint_selected_scopes_target1_v22_stream','checkpoint_selected_scopes_target1_v23_stream').replace('helper v22 keeps','helper v23 keeps').replace('21originalP0partials plus','22originalP0partials plus')
ast.parse(s);(R/'tools/checkpoint_next_closed_scope_OP_v10.py').open('xb').write(s.encode())
s=(R/'tools/stage_E968_partial_OP.py').read_bytes().decode().replace('E968','E976');ast.parse(s);(R/'tools/stage_E976_partial_OP.py').open('xb').write(s.encode())
write('data/metadata/OP_checkpoint_v23_preparation.json',dict(utc=now(),prior_core_SHA256=sha('tools/checkpoint_selected_scopes_target1_v22_stream.py'),new_core_SHA256=sha('tools/checkpoint_selected_scopes_target1_v23_stream.py'),new_wrapper_SHA256=sha('tools/checkpoint_next_closed_scope_OP_v10.py'),all_prior_checks_preserved=True,E976_22nd_original_partial_and_absences_protected=True,public_example_quarantine_flag_propagated=True,no_original_final_backfill=True))
print('v23 adds E976 original claim partial/absences and public-example quarantine propagation; prior checks preserved.')
