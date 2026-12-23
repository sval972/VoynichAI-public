from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
old='tools/checkpoint_selected_scopes_target1_v26_stream.py';s=(R/old).read_bytes().decode()
s=s.replace('[13,14,15,16,17,18,19,20,21,22,23,24]','[13,14,15,16,17,18,19,20,21,22,23,24,25]')
needle="'E976','E978','E981'] else";assert needle in s;s=s.replace(needle,"'E976','E978','E981','E983'] else",1)
needle="'E981':'PARTIAL_ORIGINAL_METADATA_READING_TRUNCATED'}.get";assert needle in s;s=s.replace(needle,"'E981':'PARTIAL_ORIGINAL_METADATA_READING_TRUNCATED','E983':'PARTIAL_POST_SOURCE_CLOSURE_UNSUPPORTED_NONPASS'}.get",1)
check="""  if scope=='E983':
   assert scope not in exceptions and a['additional_original_P0_partial']and a['logical_GET_open_calls']==1 and a['actual_metadata_actors_started']==2 and a['acquired_source_UTF8_decodes']==a['acquired_source_code_executions']==0 and a['original_metadata_final_EXISTS']and a['all_owned_children_ended']and a['normal_closure_not_started_or_backfilled'];exceptions[scope]=a['P0'];assert all(not(R/p).exists()for p in a['original_missing_paths']);assert sha(a['original_metadata_final'])==a['original_metadata_final_SHA256'];original=read(a['original_metadata_final']);assert original['P0']=='PASS_SCOPED_PROVENANCE'and original['prediction_pass']is None
"""
needle="  if scope=='E981':";assert needle in s;s=s.replace(needle,check+needle,1)
needle="('OP_E981_partial_closure_v1'if scope=='E981'else";assert needle in s;s=s.replace(needle,"('OP_E983_partial_closure_v1'if scope=='E983'else 'OP_E981_partial_closure_v1'if scope=='E981'else",1)
check=""" if 'E983'in exceptions:
  a=read('data/metadata/E983_process_partial.json');assert a['P0']=='PARTIAL_POST_SOURCE_CLOSURE_UNSUPPORTED_NONPASS'and a['logical_GET_open_calls']==1 and a['source_status']=='TRANSPORT_ERROR'and a['source_error_type']=='URLError'and a['original_metadata_final_EXISTS']and a['normal_closure_not_started_or_backfilled']and a['all_owned_children_ended'];assert all(not(R/p).exists()for p in a['original_missing_paths']);assert sha(a['original_metadata_final'])==a['original_metadata_final_SHA256'];assert read(a['original_metadata_final'])['prediction_pass']is None;assert sorted(p.name for p in(R/'results/E983/v1/raw').iterdir())==['packet.json']
"""
needle=" if 'E981'in exceptions:";assert needle in s;s=s.replace(needle,check+needle,1)
needle="partial_count==(24 if 'E981'in exceptions";assert needle in s;s=s.replace(needle,"partial_count==(25 if 'E983'in exceptions else 24 if 'E981'in exceptions",1)
s=s.replace('+E981original-reading-if-present)', '+E981original-reading-if-present+E983unsupported-closure-if-present)')
ast.parse(s);target='tools/checkpoint_selected_scopes_target1_v27_stream.py';(R/target).open('xb').write(s.encode())
oldw='tools/checkpoint_next_closed_scope_OP_v13.py';s=(R/oldw).read_bytes().decode().replace('checkpoint_selected_scopes_target1_v26_stream','checkpoint_selected_scopes_target1_v27_stream').replace('24originalP0partials','25originalP0partials').replace("s=s.replace('helperv25','helperv26',1)","s=s.replace('helperv25','helperv27',1).replace('helperv26','helperv27',1)")
ast.parse(s);targetw='tools/checkpoint_next_closed_scope_OP_v14.py';(R/targetw).open('xb').write(s.encode())
s=(R/'tools/stage_E981_partial_OP.py').read_bytes().decode().replace('E981','E983');ast.parse(s);(R/'tools/stage_E983_partial_OP.py').open('xb').write(s.encode())
write('data/metadata/checkpoint199_helper_preparation.json',dict(utc=now(),old_core_SHA256=sha(old),new_core_SHA256=sha(target),old_wrapper_SHA256=sha(oldw),new_wrapper_SHA256=sha(targetw),new_E983_original_partial_and_metadata_final_None_protected=True,old_24partials_and_LFS_checks_preserved=True,no_old_helper_or_missing_original_modified=True))
print('Checkpoint199 helpers preserve E983 original partial plus all24 earlier partials and existing metadata finals.')
