from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now,local
source='tools/checkpoint_selected_scopes_target1_v11_stream.py';s=local(source).read_text(encoding='utf8')
old="a=read(f'data/metadata/{scope}_process_partial.json' if scope in ['E870','E872','E884','E899','E917'] else f'results/{scope}/v1/independent_audit.json')"
new="a=read('data/metadata/E933_pre_source_gate_stop.json' if scope=='E933' else f'data/metadata/{scope}_process_partial.json' if scope in ['E870','E872','E884','E899','E917'] else f'results/{scope}/v1/independent_audit.json')"
assert s.count(old)==1;s=s.replace(old,new)
old="'E901':'NOT_READY_TECHNICAL_GATE','E917'";new="'E901':'NOT_READY_TECHNICAL_GATE','E933':'NOT_READY_TECHNICAL_GATE','E917'";assert old in s;s=s.replace(old,new)
old="read('data/metadata/E870_inventory_code_freeze.json' if scope=='E870' else f'data/metadata/{scope}_code_freeze.json')['runtime_files']";new="read('data/metadata/E933_pre_source_gate_stop.json' if scope=='E933' else 'data/metadata/E870_inventory_code_freeze.json' if scope=='E870' else f'data/metadata/{scope}_code_freeze.json')['runtime_files']";assert old in s;s=s.replace(old,new)
old="[('OP_E870_inventory_final_v1' if scope=='E870'";new="[('OP_E933_stop_record_v1' if scope=='E933' else 'OP_E870_inventory_final_v1' if scope=='E870'";assert old in s;s=s.replace(old,new)
marker=" if 'E901' in {x['scope'] for x in older+new}:"
extra=""" if 'E933'in{x['scope']for x in older+new}:
  saved=read('data/metadata/E933_pre_source_gate_stop.json');assert saved['P0']=='NOT_READY_TECHNICAL_GATE'and saved['P1']=='PRE_SOURCE_IMAGE_TOOL_CONTRACT_NOT_READY'and saved['prediction_pass']is None and saved['is_original_P0_partial']is False and saved['all_owned_children_ended']and saved['actual_scientific_source_pipeline_started']is False
  assert saved['actual_source_pixel_decodes']==saved['actual_source_view_calls']==saved['observer_image_emissions']==0 and saved['owned_fixture_view_image_calls']==1 and saved['raw_unmatched_owned_tool_return_fully_retained']is False and saved['which_detail_or_dataURL_condition_failed']=='UNKNOWN_NOT_RECORDED'and saved['original_scientific_final_not_backfilled']
  assert all(not(R/p).exists()for p in saved['original_missing_paths'])and 'E933'not in exceptions
  q=read('results/E933/v1/owned_tool_qualification.json');assert q['status']=='FAIL'and q['tool_raised']is False and q['returned']['emit_ready']is False and q['actual_source_views']==0 and q['image_emitted_to_observer']is False
"""
assert s.count(marker)==1;s=s.replace(marker,extra+marker)
old="({'E901'}if 'E901'in{x['scope']for x in older+new}else set())";new="{scope for scope in ['E901','E933']if scope in{x['scope']for x in older+new}}";assert old in s;s=s.replace(old,new)
old='selected_unique_runtime_checks=len(runtime),older_internal_artifacts_globally_replayed=False'
new="selected_unique_runtime_checks=len(runtime),fresh_pre_source_technical_stop_scopes=[s for s in scopes if s=='E933'],historical_pre_source_technical_stop_scopes=[x['scope']for x in older+new if x['scope']=='E933'],older_internal_artifacts_globally_replayed=False"
assert old in s;s=s.replace(old,new);ast.parse(s);target='tools/checkpoint_selected_scopes_target1_v12_stream.py';local(target).open('xb').write(s.encode())
write('data/metadata/checkpoint_v12_pre_source_stop_note.json',dict(utc=now(),old_helper=source,old_helper_SHA256=sha(source),new_helper=target,new_helper_SHA256=sha(target),operational_stop_classification_only=True,E933_authority='data/metadata/E933_pre_source_gate_stop.json',E933_actual_code_freeze_permit_pixels_view_scientific_final_preserved_ABSENT=True,no_original_scientific_final_or_stage_backfilled=True,original_P0_partials_17_unchanged=True,complete_technical_nonpasses_E901_E933_separate=True,E933_raw_unmatched_owned_return_missing_explicit=True,old_helpers_manifests_and_scientific_results_unchanged=True,does_not_authorize_future_image_view=True))
print('Checkpointv12 admits E933pre-source technical stop authority without fakeactualfreeze/final; oldv11 preserved.')
