from pathlib import Path
import json,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write
B='results/E899/v1';pipeline=json.loads((R/B/'pipeline_receipt.json').read_bytes().decode('utf8'));children=pipeline['processes']
assert pipeline['all_children_ended']==True and pipeline['complete']==False and [c['name']for c in children]==['request']
assert children[0]['ended']==True and children[0]['timed_out']==True and children[0]['returncode']not in [0,None]
missing=[B+'/run/acquisition.json',B+'/run/response_headers.json',B+'/run/private_request_error.json',B+'/run/producer.json',B+'/run/reference.json',B+'/independent_audit.json',B+'/reading','data/metadata/E899_reading_input.json','logs/storage_resume_2026_10_03/OP_E899_final_v1_guard.json','logs/storage_resume_2026_10_03/OP_E899_prepare_reading_v1_guard.json']
for name in missing:assert not(R/name).exists()
assert(R/B/'raw').is_dir()and not any((R/B/'raw').iterdir());sizes={k:(R/B/'run'/k).stat().st_size for k in ['request.stdout','request.stderr']};assert all(z==0 for z in sizes.values())
write(B+'/deadline_reference_observation_OP.json',{'original_missing_paths':missing,'original_raw_directory_exists_empty':True,'original_request_output_file_sizes':sizes,'one_request_child_started':True,'request_timed_out_and_reaped':True,'producer_or_reference_children_started':False,'actual_HTTP_GET_count':None,'actual_network_bytes_received':None,'retained_entity_bytes':0,'all_owned_children_ended':True})
