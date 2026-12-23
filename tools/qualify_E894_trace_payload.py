from pathlib import Path
import sys,struct,time,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E894_io as io
from tools.E893_check import raw_file
from tools.E894_producer import trace as p
from tools.E894_reference import trace as q
OUT=io.BASE+'/qualification/owned_payload';io.local(OUT).mkdir(parents=True);raw=struct.pack('<f',.25)*(3*224*224);path=OUT+'/OWNED_F32.bin';io.local(path).open('xb').write(raw);record=dict(path=path,shape=[3,224,224],bytes=len(raw),SHA256=io.sha(path),dtype='LE_F32',finite_checked=True);reg=io.read(io.REG);cases=[];timings=[]
def invoke():
 for i in range(52):assert raw_file(record,OUT,[3,224,224],finite=True)==raw
 return dict(valid=True,state={'valid':True},F64=None)
for fn in [p,q]:
 begin=time.monotonic();r=fn(invoke,io.local(reg['original_checker_path']),reg['key_whitelist']);seconds=time.monotonic()-begin;assert r['markers']==[]and r['trace_restored']and seconds<40;cases.append(fn.__module__+'_52owned_full_tensor_reads_no_foreign_trace');timings.append(seconds)
assert not any(n in sys.modules for n in ['PIL','torch','open_clip','numpy']);io.write(io.BASE+'/qualification_trace_payload.json',dict(utc=io.now(),status='PASS',case_count=len(cases),cases=cases,seconds=timings,one_owned_payload_bytes=len(raw),repeated_reads_per_tracer=52,actual_E893_artifact_traces_or_scores=0));print(json.dumps(dict(status='PASS',cases=len(cases),seconds=timings)))
