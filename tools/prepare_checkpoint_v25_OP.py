from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
s=(R/'tools/checkpoint_selected_scopes_target1_v24_stream.py').read_bytes().decode()
s=s.replace('[13,14,15,16,17,18,19,20,21,22,23]','[13,14,15,16,17,18,19,20,21,22,23,24]').replace("'E976','E978']","'E976','E978','E981']").replace("'E978':'PARTIAL_PRE_SOURCE_FREEZE_BUILTIN_RUNTIME'","'E978':'PARTIAL_PRE_SOURCE_FREEZE_BUILTIN_RUNTIME','E981':'PARTIAL_ORIGINAL_METADATA_READING_TRUNCATED'")
at=s.index("  if scope=='E978':")
s=s[:at]+'''  if scope=='E981':
   assert scope not in exceptions and a['additional_original_P0_partial'] and a['actual_GET_calls_started']==1 and a['actual_metadata_actors_started']==2 and a['member_payload_decompressions']==0 and a['original_metadata_final_EXISTS']and a['all_owned_children_ended']and a['normal_reading_return_and_closure_not_backfilled'];exceptions[scope]=a['P0'];assert all(not(R/p).exists()for p in a['original_missing_paths']);assert sha(a['original_metadata_final'])==a['original_metadata_final_SHA256'];original=read(a['original_metadata_final']);assert original['P0']=='PASS_SCOPED_PROVENANCE'and original['prediction_pass']is False
'''+s[at:]
s=s.replace("('OP_E978_partial_closure_v1'if scope=='E978'else","('OP_E981_partial_closure_v1'if scope=='E981'else 'OP_E978_partial_closure_v1'if scope=='E978'else")
at=s.index(" if 'E978'in exceptions:")
s=s[:at]+''' if 'E981'in exceptions:
  a=read('data/metadata/E981_process_partial.json');assert a['P0']=='PARTIAL_ORIGINAL_METADATA_READING_TRUNCATED'and a['original_metadata_final_EXISTS']and a['member_payload_decompressions']==0 and a['normal_reading_return_and_closure_not_backfilled']and a['all_owned_children_ended'];assert all(not(R/p).exists()for p in a['original_missing_paths']);assert sha(a['original_metadata_final'])==a['original_metadata_final_SHA256'];assert read(a['original_metadata_final'])['prediction_pass']is False
'''+s[at:]
s=s.replace("partial_count==(23 if 'E978'in exceptions","partial_count==(24 if 'E981'in exceptions else 23 if 'E978'in exceptions").replace('E978pre-source-freeze-if-present)','E978pre-source-freeze-if-present+E981original-reading-if-present)')
ast.parse(s);(R/'tools/checkpoint_selected_scopes_target1_v25_stream.py').open('xb').write(s.encode())
s=(R/'tools/checkpoint_next_closed_scope_OP_v11.py').read_bytes().decode().replace('checkpoint_selected_scopes_target1_v24_stream','checkpoint_selected_scopes_target1_v25_stream').replace('helper v24 keeps','helper v25 keeps').replace('23originalP0partials plus','24originalP0partials plus');ast.parse(s);(R/'tools/checkpoint_next_closed_scope_OP_v12.py').open('xb').write(s.encode())
s=(R/'tools/stage_E978_partial_OP.py').read_bytes().decode().replace('E978','E981');ast.parse(s);(R/'tools/stage_E981_partial_OP.py').open('xb').write(s.encode())
write('data/metadata/OP_checkpoint_v25_preparation.json',dict(utc=now(),prior_core_SHA256=sha('tools/checkpoint_selected_scopes_target1_v24_stream.py'),new_core_SHA256=sha('tools/checkpoint_selected_scopes_target1_v25_stream.py'),new_wrapper_SHA256=sha('tools/checkpoint_next_closed_scope_OP_v12.py'),all_prior_checks_preserved=True,E981_24th_original_reading_partial_protected=True,original_metadata_final_EXISTS_and_False_preserved=True,normal_reading_return_and_closure_absences_protected=True,no_original_view_or_source_rerun=True))
print('v25 protects E981truncated original reading and unchanged existing metadataFalse final; all prior checks preserved.')
