from pathlib import Path
import sys,urllib.error
from io import BytesIO
from email.message import Message
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E939_io as io
from tools.E939_request import capture,body
from tools.E939_driver import run,review
assert io.read(io.BASE+'/qualification.json')['status']=='PASS'
q=io.BASE+'/qualification/completion_controls';io.local(q).mkdir(exist_ok=False);root=q+'/headerless';io.local(root).mkdir();raw=root+'/entity_ABSENT.bin'
def no_source():raise urllib.error.URLError('Owned simulated opener refusal; no network')
r=capture(no_source,root,raw);assert not r['success']and r['metadata_gates']is None and not io.local(raw).exists()and r['GET_attempts']==1;assert review(root,raw)==r
a=run(root,raw,q+'/headerless_run',q+'/headerless_final.json',synthetic=True);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['P1']=='NOT_READY_SOURCE_ACQUISITION'and a['prediction_pass']is None and not a['actors']
class Response(BytesIO):
 status=200
 def __init__(self,b):
  super().__init__(b);self.headers=Message();self.headers['Content-Type']='application/json';self.headers['Content-Length']=str(len(b))
 def geturl(self):return io.URL
good=io.local(io.BASE+'/qualification/source_positive/entity.bin').read_bytes();root=q+'/declared_length';io.local(root).mkdir();raw=root+'/entity.bin';r=capture(lambda:Response(good),root,raw);assert r['success']and review(root,raw)==r;a=run(root,raw,q+'/length_run',q+'/length_final.json',synthetic=True);assert a['prediction_pass']is True
clock=iter([0.,21.]);target=q+'/body_clock_empty.bin';receipt=dict(success=False,EOF=False)
try:body(Response(good),io.local(target),dict(declared_length=len(good)),receipt,clock=lambda:next(clock))
except TimeoutError:pass
else:raise AssertionError('bodydeadline')
assert io.local(target).stat().st_size==0 and not receipt['success']and not receipt['EOF']
io.write(io.BASE+'/completion_qualification.json',dict(utc=io.now(),status='PASS',headerless_complete_failure_final=q+'/headerless_final.json',positive_declared_length_final=q+'/length_final.json',body_clock_refused_before_read=True,all_owned_children_ended=True,owned_only=True,network_requests=0,no_actual_source_request=True));print('E939 headerlesscompletedfailure/declaredlengthpositive/bodyclock controls PASS; no source.')
