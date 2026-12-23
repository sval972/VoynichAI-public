from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now,local
source='tools/checkpoint_selected_scopes_target1_v10_stream.py';s=local(source).read_text(encoding='utf8')
marker=" x=dict(completed_technical_nonpass_scopes="
assert s.count(marker)==1
extra=""" current_encoded_scopes=[scope for scope in scopes if scope=='E932']
 historical_encoded_scopes=[x['scope'] for x in older+new if x['scope']=='E932']
 for scope in current_encoded_scopes:
  exposure=read('data/metadata/'+scope+'_exposure_log.json')
  assert exposure['scope']=='KNOWN_TRAIN_LOCAL_ENCODED_ENTITY_HASH_AND_HEADER_METADATA_ONLY'and exposure['source_bytes']==2458868 and exposure['source_SHA256']=='81223a0b0aa0a24fe821cf62a9bdf4ac504f222ab3cfcb89fcedd7946bceada0'
  assert exposure['pixel_or_entropy_scan_decode']is False and exposure['image_or_source_projection_views']==0 and exposure['transcription_or_corpus_body_read']is False and exposure['new_network_requests']==0 and exposure['no_separately_addressed_protected_entity_or_decoded_text']and exposure['physical_frame_contents_and_border_NOT_VERIFIED']and exposure['layout_view_not_authorized']
"""
s=s.replace(marker,extra+marker)
old='no_local_native_or_protected_body_request=True,no_native_feature_design_or_statistics_or_calibration_or_training=True'
new="no_local_native_or_protected_body_request=not bool(current_encoded_scopes),fresh_local_native_encoded_image_hash_header_scopes=current_encoded_scopes,historical_encoded_image_hash_header_scopes=historical_encoded_scopes,fresh_scope_no_native_transcription_or_decoded_pixel_body_request=True,fresh_scope_no_deliberately_addressed_protected_logical_entity=True,encoded_entity_frame_boundary_not_verified=bool(current_encoded_scopes),no_native_feature_design_or_statistics_or_calibration_or_training=True"
assert s.count(old)==1;s=s.replace(old,new);ast.parse(s)
target='tools/checkpoint_selected_scopes_target1_v11_stream.py';local(target).open('xb').write(s.encode())
write('data/metadata/checkpoint_v11_encoded_scope_note.json',dict(utc=now(),old_helper=source,old_helper_SHA256=sha(source),new_helper=target,new_helper_SHA256=sha(target),operational_recording_change_only=True,old_versions_and_original_scientific_results_unchanged=True,new_E932_local_encoded_body_reads_explicit=True,no_pixel_or_transcription_or_protected_logical_entity_admission=True,scope_fields_fresh_vs_historical_explicit=True,original_P0_partial_count_17_and_E901_nonpass_separate_unchanged=True,does_not_authorize_any_future_view=True))
print('Checkpointv11 records E932encoded-body hashing/header processing explicitly; oldv10 preserved.')
