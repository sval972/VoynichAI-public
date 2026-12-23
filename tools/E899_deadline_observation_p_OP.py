from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,local
B='results/E899/v1';p=read(B+'/pipeline_receipt.json');assert p['complete']is False and p['all_children_ended']is True and len(p['processes'])==1
c=p['processes'][0];assert c['name']=='request'and c['timed_out']is True and c['ended']is True and c['returncode']!=0
missing=[B+'/run/acquisition.json',B+'/run/response_headers.json',B+'/run/private_request_error.json',B+'/run/producer.json',B+'/run/reference.json',B+'/independent_audit.json',B+'/reading','data/metadata/E899_reading_input.json','logs/storage_resume_2026_10_03/OP_E899_final_v1_guard.json','logs/storage_resume_2026_10_03/OP_E899_prepare_reading_v1_guard.json']
assert all(not local(v).exists()for v in missing)and local(B+'/raw').is_dir()and list(local(B+'/raw').iterdir())==[]
sizes={k:local(B+'/run/'+k).stat().st_size for k in ['request.stdout','request.stderr']};assert sizes=={'request.stdout':0,'request.stderr':0}
write(B+'/deadline_producer_observation_OP.json',dict(original_missing_paths=missing,original_raw_directory_exists_empty=True,original_request_output_file_sizes=sizes,one_request_child_started=True,request_timed_out_and_reaped=True,producer_or_reference_children_started=False,actual_HTTP_GET_count=None,actual_network_bytes_received=None,retained_entity_bytes=0,all_owned_children_ended=True))
print('E899 operational deadline observation saved; no source content or network-cause inference')
