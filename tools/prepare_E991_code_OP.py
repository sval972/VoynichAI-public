from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
for p,h in read('data/metadata/E991_preregistration.json')['bindings'].items():assert sha(p)==h,p
names=['E990_io.py','E986_worker.py','E986_actual_driver_entry.py','final_E986.py','qualify_E986_outer.py','build_E986_OP.py','issue_E986_launch_permit.py','prepare_E986_reading.py','record_E986_reading.py','prepare_E986_owned_presentation_OP.py','prepare_E986_stage_manifest_OP.py']
for name in names:
 old='E990'if name=='E990_io.py'else'E986';s=(R/'tools'/name).read_text(encoding='utf8').replace(old,'E991')
 if name=='E986_worker.py':s=s.replace('from tools.E991_tree_A','from tools.E991_control_A').replace('from tools.E991_tree_B','from tools.E991_control_B').replace('CACHED_TREE_OR_ANCHOR_CONTRACT_REFUSAL','EDITORIAL_CACHE_OR_CALIBRATION_CONTRACT_REFUSAL').replace('E991 cached Git-tree actor ended; no blob/commit/source-code body followed.','E991 editorial calibration actor ended; numeric/hash ledger only, no source text or selected path.')
 if name=='final_E986.py':s=s.replace('limit=60','limit=60 if synthetic else 600').replace('no body text decoded or displayed','no source text or coordinates human displayed')
 if name=='issue_E986_launch_permit.py':s=s.replace("['run','independent_audit.json','raw']","['run','independent_audit.json','reading']").replace('actual local byte-integrity evaluation','actual editorial alignment calibration')
 if name=='prepare_E986_reading.py':s=s.replace('only_target_candidate_metadata=True','only_aggregate_editorial_calibration=True').replace('no_other_paths_or_blob_commit_code_body=True','no_source_text_or_coordinate_listing=True')
 if name=='record_E986_reading.py':s=s.replace('no_payload_or_unshown_candidate_read=True','no_source_text_or_coordinate_listing_read=True')
 ast.parse(s);(R/'tools'/name.replace(old,'E991')).open('xb').write(s.encode())
write('data/metadata/E991_code_preparation.json',dict(utc=now(),templates={('tools/'+n):sha('tools/'+n)for n in names},source_cache_not_decoded=True,independent_streaming_full_buffer_readers_and_calibration_algorithms=True,shared_canonical_gzip_ledger_serialization_not_scientific_selection=True,no_actual_source_or_native_input=True))
print('E991 execution framework prepared; no paired source-cache decoding or model/holdout input.')
