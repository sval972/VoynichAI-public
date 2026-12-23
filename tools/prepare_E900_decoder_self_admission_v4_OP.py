from pathlib import Path
import sys,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,local,now
p=read('results/E900/v1/qualification/decoder_v3/run/policy_probe_before_assertion.json');assert len(p['denials'])==4 and sum(x['own_qualification_code']for x in p['denials'])==3 and sum(x['owned_standin']for x in p['denials'])==1
old={}
for name in ['tools/E900_decoder_qualification_worker.py','tools/qualify_E900_decoders.py']:
 b=local(name).read_bytes();a='results/E900/v1/pre_freeze_editions/'+Path(name).name+'.before_self_admission_v4.bin';local(a).open('xb').write(b);old[name]=dict(archive=a,SHA256=hashlib.sha256(b).hexdigest())
q=local('tools/E900_decoder_qualification_worker.py');s=q.read_bytes().decode('utf8');needle="policy.read_files.update(local(p)for p in cfg['allowed_tool_files']);results=[]";assert s.count(needle)==1;s=s.replace(needle,"policy.read_files.update(local(p)for p in cfg['allowed_tool_files']);policy.read_files.add(Path(__file__).resolve());results=[]",1);q.write_bytes(s.encode('utf8'))
q=local('tools/qualify_E900_decoders.py');s=q.read_bytes().decode('utf8').replace('decoder_v3','decoder_v4').replace('qualification_decoders_v3.json','qualification_decoders_v4.json');q.write_bytes(s.encode('utf8'))
write('data/metadata/E900_decoder_self_admission_v4.json',dict(utc=now(),prior_sources=old,v3_observed_three_current_qualification_source_reads_and_one_owned_standin_denial=True,requesting_caller_or_reason_for_source_reads_not_traced=True,v1_exact_in_memory_denials_unretained=True,prospective_fix='Admit only current qualification script itself, as production worker already admits its own exact code file',production_worker_profile_encoder_contract_unchanged=True,production_bit_identity_gate_unchanged=True,no_new_baseline_class_heading_or_actual_source_admission=True,all_old_failures_preserved=True))
print('Preserved v3; v4 admits only the qualification script self-file, no production policy change')
