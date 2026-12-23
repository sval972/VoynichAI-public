from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
for p,h in read('data/metadata/E988_preregistration.json')['bindings'].items():assert sha(p)==h,p
names=['E986_io.py','E986_worker.py','final_E986.py','qualify_E986_outer.py','build_E986_OP.py','issue_E986_launch_permit.py','prepare_E986_reading.py','record_E986_reading.py','prepare_E986_owned_presentation_OP.py','prepare_E986_stage_manifest_OP.py']
for name in names:
 s=(R/'tools'/name).read_text(encoding='utf8').replace('E986','E988')
 if name=='E986_worker.py':s=s.replace('E988_tree_A','E988_content_A').replace('E988_tree_B','E988_content_B').replace('CACHED_TREE_OR_ANCHOR_CONTRACT_REFUSAL','FIXED_LITERAL_CERTIFICATE_CONTRACT_REFUSAL').replace('E988 cached Git-tree actor ended; no blob/commit/source-code body followed.','E988 literal universal-match actor ended; aggregate output only, no chosen path or source characters.')
 if name=='final_E986.py':s=s.replace('limit=60','limit=60 if synthetic else 960').replace('E988 exact immutable-config outer complete; no body text decoded or displayed.','E988 exact immutable-config outer complete; no source characters or representative path displayed.')
 if name=='issue_E986_launch_permit.py':
  s=s.replace("for p in ['run','independent_audit.json','raw']:assert not io.local(io.BASE+'/'+p).exists()","for p in ['run','independent_audit.json','reading']:assert not io.local(io.BASE+'/'+p).exists()\nassert not io.local(io.read(io.SOURCE)['private_root']).exists()")
  s=s.replace('actual local byte-integrity evaluation','actual local universal-match certificate')
 if name=='prepare_E986_reading.py':s=s.replace('no other repository path or payload displayed','no source character or coordinate displayed').replace('only_target_candidate_metadata=True','only_aggregate_certificate_metadata=True').replace('no_other_paths_or_blob_commit_code_body=True','no_source_text_or_coordinate_listing=True')
 if name=='record_E986_reading.py':s=s.replace('no_payload_or_unshown_candidate_read=True','no_source_text_or_coordinate_listing_read=True').replace('no omitted-candidate replay','no source or omitted-view replay')
 ast.parse(s);(R/'tools'/name.replace('E986','E988')).open('xb').write(s.encode())
write('data/metadata/E988_code_preparation.json',dict(utc=now(),templates={('tools/'+n):sha('tools/'+n)for n in names},new_math_algorithms_previously_owned_oracle_qualified=True,no_actual_source_decode_or_computation=True,private_numerical_outputs_not_release_inputs=True))
print('E988 existing strict execution framework prepared; source-specific certificate not run.')
