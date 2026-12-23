from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
for p,h in read('data/metadata/E986_preregistration.json')['bindings'].items():assert sha(p)==h,p
names=['E984_io.py','E984_driver.py','E984_worker.py','E984_actual_driver_entry.py','build_E984_OP.py','final_E984.py','issue_E984_launch_permit.py','E984_runtime.py','qualify_E984_outer.py']
for name in names:
 s=(R/'tools'/name).read_bytes().decode().replace('\r\n','\n').replace('E984','E986')
 if name=='E984_driver.py':s=s.replace(',stem,180)',',stem,20)').replace('local_historical_pair_DEVELOPMENT_not_native_or_physical_abbreviation_evidence','cached_Git_metadata_DEVELOPMENT_not_payload_role_or_commit_authentication')
 if name=='E984_worker.py':s=s.replace('E986_align_A','E986_tree_A').replace('E986_align_B','E986_tree_B').replace('OverflowError,OSError','OverflowError,RecursionError,OSError').replace('LOCAL_INPUT_OR_ALIGNMENT_CONTRACT_REFUSAL','CACHED_TREE_OR_ANCHOR_CONTRACT_REFUSAL').replace('local scalar-alignment actor ended; no source text human-displayed.','cached Git-tree actor ended; no blob/commit/source-code body followed.')
 if name=='final_E984.py':s=s.replace('limit=450','limit=60')
 if name=='qualify_E984_outer.py':s=s.replace("('censored',None)","('nonpass',None)")
 ast.parse(s);(R/'tools'/name.replace('E984','E986')).open('xb').write(s.encode())
s=(R/'tools/prepare_E984_owned_presentation_OP.py').read_bytes().decode().replace('E984','E986');ast.parse(s);(R/'tools/prepare_E986_owned_presentation_OP.py').open('xb').write(s.encode())
write('data/metadata/E986_code_preparation.json',dict(utc=now(),templates={('tools/'+n):sha('tools/'+n)for n in names},independent_tree_structure_serialization_and_candidate_inventory=True,local_raw_tree_not_tracked=True,no_commit_body_or_actual_tree_interpretation_yet=True))
print('E986 local metadata-only two-actor framework prepared; no commit/blob/code body or actual tree interpretation.')
