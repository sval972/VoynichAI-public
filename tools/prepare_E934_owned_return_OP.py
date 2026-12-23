from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now,local
c=read('logs/resume_20261019_checkpoint_149.json');assert c['closed_scopes']==233 and c['total_original_P0_partial_scopes']==17 and c['completed_technical_nonpass_scopes']==['E901','E933']
a=read('data/metadata/E933_pre_source_gate_stop.json');assert a['actual_scientific_source_pipeline_started']is False and all(not local(p).exists()for p in a['original_missing_paths'])
q=read('results/E933/v1/owned_tool_qualification.json');assert q['status']=='FAIL'and q['actual_source_views']==0 and q['returned']['raw_unmatched_payload_fully_retained']is False
paths=['experiments/E934_design_brief.md','tools/prepare_E934_owned_return_OP.py','data/metadata/E933_pre_source_gate_stop.json','results/E933/v1/owned_tool_qualification.json','results/E933/v1/view_helper_qualification.json','results/E933/report_artifact_manifest.json','reports/E933_PRE_SOURCE_IMAGE_RETURN_GATE_STOP_REPORT.md','experiments/E933_KNOWN_FRAME_LAYOUT_PROTOCOL.md','data/metadata/E933_view_helpers.js.txt','logs/resume_20261019_checkpoint_149.json']
write('data/metadata/E934_owned_return_preparation.json',dict(utc=now(),registered=False,executed=False,source_free=True,proposed_owned_dimensions=[11,7],actual_source_files_not_inputs=True,proposed_tool='view_image',proposed_detail_requested='original',owned_tool_call_cap=1,observer_image_emission_cap=0,raw_serialized_return_cap=2**20,scope_storage_cap=32*2**20,no_URL_or_page_retrieval_history_needed=True,E933_original_missing_stages_preserved=True,E933_return_shape_MIME_detail_resolution_cause_UNKNOWN=True,proposed_named_capability='Complete bounded owned-return retention and independent typedpayload/sourceidentity audit',no_alternate_client_or_manuscript_scope_execution=True,bindings={p:sha(p)for p in paths}))
print('E934 owned-only complete-return diagnostic draft prepared; no fixture/tool/native use.')
