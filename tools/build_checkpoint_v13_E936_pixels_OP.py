from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
source='tools/checkpoint_selected_scopes_target1_v12_stream.py';dest='tools/checkpoint_selected_scopes_target1_v13_stream.py';s=(R/source).read_text('utf8');old_hash=sha(source)
assert read('results/E936/v1/independent_audit.json')['P1']=='COARSE_TEXT_REGION_ASSESSABLE_ONLY'
old=" current_encoded_scopes=[scope for scope in scopes if scope=='E932']"
new=""" current_decoded_scopes=[scope for scope in scopes if scope=='E936']
 historical_decoded_scopes=[x['scope']for x in older+new if x['scope']=='E936']
 if historical_decoded_scopes:
  ep='data/metadata/E936_exposure_log.json';em=read('results/E936/report_artifact_manifest.json');assert sha(ep)==em['hashes'][ep];checked[ep]=sha(ep);exposure=read(ep)
  assert exposure['scope']=='KNOWN_TRAIN_FULLFRAME_PIXEL_DECODE_AND_OLD_EXTENT_VIEW'and exposure['source_SHA256']=='81223a0b0aa0a24fe821cf62a9bdf4ac504f222ab3cfcb89fcedd7946bceada0'and exposure['source_bytes']==2458868
  assert exposure['scientific_source_JPEG_RGB_decodes']==2 and exposure['source_RGB_bytes_per_actor']==31278807 and exposure['scientific_crop_RGB_bytes_per_actor']==24151155 and exposure['reference_crop_PNG_pixel_decode']
  assert exposure['fullframe_border_pixels_machine_processed_but_not_emitted']and exposure['physical_frame_and_border_ownership_NOT_VERIFIED']and exposure['old_fixed_envelope']==[224,150,2569,3583]and exposure['view_dimensions']==[2345,3433]
  assert exposure['source_view_tool_calls']==exposure['observer_image_emissions']==1 and exposure['view_return_status']=='COMPLETE'and exposure['MIME_prefix_only_presentation_conversion']and exposure['returned_MIME']=='application/octet-stream'and exposure['presentation_MIME']=='image/png'
  assert exposure['known_primed_repeated_development_not_independent_confirmation']and exposure['coarse_exploratory_layout_observation']and exposure['no_native_transcription_or_selection_body']and exposure['no_native_statistical_feature_fit_calibration_or_training']and exposure['no_deliberately_addressed_protected_entity_or_role_change']
  assert exposure['H006']=='UNTESTED'and exposure['paragraph_semantics']=='NOT_VERIFIED'and all(exposure[k]is None for k in ['language','key','meaning'])and exposure['all_owned_children_ended']and exposure['no_pending_reading_intents']
 current_encoded_scopes=[scope for scope in scopes if scope=='E932']"""
assert s.count(old)==1;s=s.replace(old,new)
changes={"historical_encoded_scopes=[x['scope'] for x in older+new if x['scope']=='E932']":"historical_encoded_scopes=[x['scope'] for x in older+new if x['scope']in ['E932','E936']]","no_local_native_or_protected_body_request=not bool(current_encoded_scopes)":"no_local_native_or_protected_body_request=not bool(current_encoded_scopes or current_decoded_scopes)","fresh_scope_no_native_transcription_or_decoded_pixel_body_request=True":"fresh_scope_no_native_transcription_or_decoded_pixel_body_request=not bool(current_decoded_scopes)","encoded_entity_frame_boundary_not_verified=bool(current_encoded_scopes)":"encoded_entity_frame_boundary_not_verified=bool(current_encoded_scopes or current_decoded_scopes)","fresh_local_native_encoded_image_hash_header_scopes=current_encoded_scopes":"fresh_local_native_encoded_image_hash_header_scopes=current_encoded_scopes,fresh_local_native_decoded_pixel_and_view_scopes=current_decoded_scopes,historical_local_native_decoded_pixel_and_view_scopes=historical_decoded_scopes,fresh_native_exploratory_coarse_layout_observation=bool(current_decoded_scopes),fresh_no_native_transcription_body_or_fitted_statistics=True,display_pipeline_internal_pixel_processing_not_traced=True"}
for a,b in changes.items():assert s.count(a)==1,a;s=s.replace(a,b)
ast.parse(s);(R/dest).open('x',encoding='utf8').write(s);assert sha(source)==old_hash
write('data/metadata/checkpoint_v13_native_pixels_note.json',dict(utc=now(),prior_helper=source,prior_helper_SHA256=old_hash,new_helper=dest,new_helper_SHA256=sha(dest),reason='E936 actually decoded fullframe native JPEG pixels twice and emitted one exact old-extent image; cannot label fresh scope sourcefree',fresh_and_historical_decoded_scope_fields_added=True,critical_E936_exposure_metadata_hash_checked_each_checkpoint=True,E932_encoded_scope_fields_preserved=True,E933_original_stop_absences_preserved=True,all_original_P0_partials_and_E901_nonpass_preserved=True,no_new_experiment_or_view=True))
print('Checkpointv13 created with explicit E936 nativepixel/view metadata; v12 and older helpers unchanged.')
