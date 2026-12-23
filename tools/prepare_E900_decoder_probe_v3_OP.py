from pathlib import Path
import sys,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,local,now
probe=read('results/E900/v1/qualification/decoder_v2/run/policy_probe_before_assertion.json');assert probe['case_count']==19 and len(probe['denials'])==4 and sum(x['owned_standin']for x in probe['denials'])==1
old={}
for p in ['tools/E900_decoder_qualification_worker.py','tools/qualify_E900_decoders.py']:
 b=local(p).read_bytes();a='results/E900/v1/pre_freeze_editions/'+Path(p).name+'.before_probe_v3.bin';local(a).open('xb').write(b);old[p]=dict(archive=a,SHA256=hashlib.sha256(b).hexdigest())
p=local('tools/E900_decoder_qualification_worker.py');s=p.read_bytes().decode('utf8');before="owned_standin=(x['path']is not None and Path(x['path']).resolve()==standin.resolve())";assert s.count(before)==1
after=before+",own_qualification_code=(x['path']is not None and Path(x['path']).resolve()==Path(__file__).resolve()),tool_basename=(Path(x['path']).name if x['path']is not None and Path(x['path']).resolve().is_relative_to(R/'tools')else None)";s=s.replace(before,after,1);p.write_bytes(s.encode('utf8'))
p=local('tools/qualify_E900_decoders.py');s=p.read_bytes().decode('utf8').replace('decoder_v2','decoder_v3').replace('qualification_decoders_v2.json','qualification_decoders_v3.json');p.write_bytes(s.encode('utf8'))
write('data/metadata/E900_decoder_probe_refinement_v3.json',dict(utc=now(),prior_sources=old,v2_observed_denials=4,v2_owned_standin_denials=1,v2_other_path_identities_not_retained=True,new_probe_only_own_code_identity_and_tool_basename=True,no_raw_foreign_paths_contents_or_frames=True,production_worker_and_profile_and_primary_criterion_unchanged=True,no_real_model_or_actual_source_features=True))
print('Preserved v2; v3 classifies current denied own-code identity without reading contents')
