from pathlib import Path
import sys,json,copy,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E887_io as io
from tools.E887_reader import text
from tools.E887_reference import finish
from tools.E856_release_gate_contract import validate
from tools.project_stream_hash_OP import sha as stream_sha
base=io.BASE+'/qualification';a=io.read(base+'/good/run/reference.json');from tools.E887_verify import check
good=check(base+'/good/run',base+'/good/inputs.json');s=text(good);assert s.isascii() and len(s)<=12000;cases=['original_synthetic_summary_bound']
redirect=check(base+'/redirect/run',base+'/redirect/inputs.json');s=text(redirect);assert 'SYNTHETIC_SIGNED_VALUE'not in s and 'not_a_credential'not in s;cases.append('server_signed_query_not_in_projection')
bad=copy.deepcopy(good);bad['producer_record']['value']['diagnostic']='X'*12001
try:text(bad)
except ValueError:cases.append('summary_cap_refuses')
else:raise AssertionError('cap')
reg=io.read(base+'/good/inputs.json')['reg'];c=good['evaluation']['fresh_check'];assert finish(c,'0'*64,reg)['positive']is False and finish(c,None,reg)['positive']is False;cases+=['native_wrong_digest_negative','native_missing_negative']
gate=dict(freeze_exists=True,freeze_guard_returncode=0,freeze_guard_storage_events=[],freeze_guard_stop_reason=None,freeze_sha256='0'*64,committed_freeze_sha256='0'*64,all_bindings_and_module_identities_verified=True,freeze_guard_finished_before_gate=True,run_absent=True,permit_absent=True);assert validate(gate);cases.append('release_gate_positive')
for k,v in [('freeze_exists',False),('freeze_guard_returncode',1),('committed_freeze_sha256','1'*64),('permit_absent',False),('run_absent',False),('freeze_guard_storage_events',['SYNTHETIC'])]:
 try:validate({**gate,k:v})
 except ValueError:cases.append('release_gate_refusal_'+k)
 else:raise AssertionError(k)
for size in [0,1,65535,65536,65537,1048577]:
 body=bytes([size%251])*size;p=base+'/stream_hash_'+str(size)+'.bin';io.local(p).open('xb').write(body);wanted=hashlib.sha256(body).hexdigest();assert io.sha(p)==stream_sha(p)==wanted;cases.append('stream_hash_'+str(size))
assert not any(n in sys.modules for n in ['torch','open_clip','numpy','PIL','safetensors'])
io.write(io.BASE+'/qualification_release.json',dict(utc=io.now(),status='PASS',source_free=True,case_count=len(cases),cases=cases,no_external_requests_or_deserialization=True));print(json.dumps(dict(status='PASS',cases=len(cases))))
