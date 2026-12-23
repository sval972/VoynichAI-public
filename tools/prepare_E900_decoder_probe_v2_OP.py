from pathlib import Path
import sys,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import local,write,now
paths=['tools/E900_decoder_qualification_worker.py','tools/qualify_E900_decoders.py'];old={}
for p in paths:
 b=local(p).read_bytes();a='results/E900/v1/pre_freeze_editions/'+Path(p).name+'.before_probe_v2.bin';local(a).parent.mkdir(parents=True,exist_ok=True);local(a).open('xb').write(b);old[p]=dict(archive=a,SHA256=hashlib.sha256(b).hexdigest())
p=local(paths[0]);s=p.read_bytes().decode('utf8');needle="assert len(policy.denied)==1 and policy.denied[0]['kind']=='UNADMITTED_PROJECT_READ'and Path(policy.denied[0]['path']).resolve()==standin.resolve()";assert s.count(needle)==1
s=s.replace(needle,"write(destination.parent.relative_to(R).as_posix()+'/policy_probe_before_assertion.json',dict(utc=now(),case_count=len(results),denials=[dict(event=x['event'],kind=x['kind'],owned_standin=(x['path']is not None and Path(x['path']).resolve()==standin.resolve()))for x in policy.denied],expected_one_owned_open_attempt=True,no_raw_denied_paths_or_frames_displayed=True))\n"+needle,1);p.write_bytes(s.encode('utf8'))
p=local(paths[1]);s=p.read_bytes().decode('utf8');assert s.count("decoder_v1")==1;s=s.replace('decoder_v1','decoder_v2').replace("B+'/qualification_decoders.json'","B+'/qualification_decoders_v2.json'");p.write_bytes(s.encode('utf8'))
write('data/metadata/E900_decoder_probe_refinement_v2.json',dict(utc=now(),prior_sources=old,prior_guard='logs/storage_resume_2026_10_03/OP_E900_decoder_qualification_v1_guard.json',old_failure='Compound own-code assertion at line32; exact failed predicate/old in-memory denial list unretained',new_probe_before_unchanged_assertion=True,new_qualification_directory='results/E900/v1/qualification/decoder_v2',actual_model_worker_encoder_contract_and_runtime_profile_unchanged=True,no_real_weight_or_ViT_or_actual_source_feature_use=True))
print('Preserved decoder qualification v1; v2 adds bounded pre-assert metadata only')
