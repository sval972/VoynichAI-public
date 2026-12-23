from pathlib import Path
import sys,copy,json
from io import BytesIO
from email.message import Message
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E919_io as io
from tools.E919_request import capture
from tools.E919_seed import URL,CAP
from tools.E919_pipeline import run
from tools.E919_verify import work
from tools.E919_claims import inventory as A
from tools.E919_claims_reference import inventory as B
from tools.E911_reference import png as PB
from tools.final_E919 import evaluate
root=io.BASE+'/qualification/v2';io.local(root).mkdir(parents=True,exist_ok=False)
class Response(BytesIO):
 def __init__(self,b,status=200,url=URL,mime='application/pdf',enc='identity',length=None):
  super().__init__(b);self.status=status;self.url=url;self.headers=Message();self.headers['Content-Type']=mime;self.headers['Content-Encoding']=enc
  if length is not None:self.headers['Content-Length']=str(length)
 def geturl(self):return self.url
http=[];body=b'%PDF-owned'
inputs=[('positive',Response(body,length=len(body)),True),('no_length',Response(body),True),('octet',Response(body,mime='application/octet-stream'),True),
 ('non200',Response(body,status=302),False),('URLchange',Response(body,url=URL+'/'),False),('wrongMIME',Response(body,mime='text/html'),False),
 ('compressed',Response(body,enc='gzip'),False),('wrong_length',Response(body,length=100),False),('declared_cap',Response(body,length=CAP+1),False),
 ('signature',Response(b'notPDF'),False),('nonASCIIlength',Response(body,length='٢'),False),('negative_length',Response(body,length=-1),False),
 ('stream_cap',Response(b'%PDF-'+b'x'*CAP),False)]
dup=Response(body);dup.headers['Content-Length']=str(len(body));dup.headers['Content-Length']=str(len(body));inputs.append(('duplicate_length',dup,False))
for name,response,want in inputs:
 result={'success':False,'EOF':False};dest=io.local(root+'/capture_'+name+'.bin')
 try:capture(response,dest,result);got=True
 except(ValueError,TimeoutError):got=False
 assert got==want and result['success']==want,name
 http.append(dict(name=name,expected=want,pass_=True))
pipelines=[]
for name,count,rotation in [('good',4,0),('short',3,0),('rotated',4,90)]:
 path=root+'/'+name+'.pdf'
 t=io.owned([io.BUNDLED,'-B','-X','utf8','tools/E919_owned_fixture.py','make',path,str(count),str(rotation)],root+'/make_'+name,20)
 io.write(root+'/make_'+name+'_terminal.json',t);assert t['returncode']==0 and t['child_ended']and not t['timeout']
 dest=root+'/'+name+'_work';ready=run(path,dest,synthetic=True);assert ready==(name=='good'),name
 independent=work(path,dest);assert independent['ready']==ready
 if name=='good':assert independent['pages'][0]['pixels']==[200,240]and len(independent['pages'])==4
 else:assert independent['state']=='NOT_READY_PDF_CONTRACT'
 pipelines.append(dict(name=name,ready=ready,verified=True))
first=io.read(root+'/good_work/frames.json')['pages'][0]
assert {k:v for k,v in first.items()if k!='PDF_page'}==PB(first['path'],first['pixels'])
bad=root+'/bad_dimensions.png';b=bytearray(io.local(first['path']).read_bytes());b[16:20]=(201).to_bytes(4,'big');io.local(bad).write_bytes(b)
t=io.owned([io.BUNDLED,'-B','-X','utf8','tools/E919_owned_fixture.py','png',bad,root+'/bad_dimensions_result.json',str(first['pixels'][0]),str(first['pixels'][1])],root+'/bad_dimensions_check',20)
io.write(root+'/bad_dimensions_check_terminal.json',t);assert t['returncode']==0 and t['child_ended']and not t['timeout']and not io.read(root+'/bad_dimensions_result.json')['ready']
try:PB(bad,first['pixels'])
except ValueError:pass
else:raise AssertionError('bad dimensions accepted by reference')
crc=root+'/bad_CRC.png';b=bytearray(io.local(first['path']).read_bytes());b[-1]^=1;io.local(crc).write_bytes(b)
try:PB(crc,first['pixels'])
except ValueError:pass
else:raise AssertionError('CRC accepted')
base=[dict(PDF_page=n,view_status='COMPLETE',claims=[],observations=['Owned full-frame reading'],inferences=[],unknowns=['Owned fixture only'],native_example_visible='NO')for n in range(1,5)]
base[0]['claims']=[dict(field='IDENTITY',literal='DIVA-HisDB',interpretation='Owned identity',confidence='HIGH',abstraction='UNKNOWN'),
 dict(field='ANNOTATION_DEFINITION',literal='layout regions',interpretation='Owned explicit region-label definition',confidence='HIGH',abstraction='LAYOUT_REGIONS')]
claimcases=[]
def check(name,rows,valid=True,pred=True):
 values=[]
 for fn in [A,B]:
  try:value=fn(rows)
  except(ValueError,KeyError,TypeError,UnicodeError):value=None
  assert(value is not None)==valid,name
  if valid:assert value['prediction_pass']is pred,name
  values.append(value)
 assert values[0]==values[1],name;claimcases.append(name)
check('positive',base)
negative=copy.deepcopy(base);negative[0]['claims']=[];check('negative',negative,pred=False)
medium=copy.deepcopy(base);medium[0]['claims'][1]['confidence']='MEDIUM';check('medium',medium,pred=False)
unknown=copy.deepcopy(base);unknown[0]['claims'][1]['abstraction']='UNKNOWN';check('unknown_abstraction',unknown,pred=False)
check('partial_window',base[:2],pred=None)
for name,mut in [('bool_page',lambda x:x[0].update(PDF_page=True)),('outoforder',lambda x:x[1].update(PDF_page=3)),('later_after_stop',lambda x:x[0].update(view_status='PARTIAL')),
 ('word_cap',lambda x:x[0]['claims'][1].update(literal='word '*26)),('wrong_field',lambda x:x[0]['claims'][1].update(field='TRANSLATION')),('claim_cap',lambda x:x[0].update(claims=x[0]['claims']*5))]:
 rows=copy.deepcopy(base);mut(rows);check(name,rows,valid=False)
fresh=[]
for name,stage,rows,wantP0,wantP1,want in [('positive','READY_FIXED_VIEWS',base,'PASS_SCOPED_PROVENANCE','EXPLICIT_ANNOTATION_DEFINITION_GROUNDED',True),
 ('negative','READY_FIXED_VIEWS',negative,'PASS_SCOPED_PROVENANCE','NO_QUALIFYING_DEFINITION_IN_FIXED_WINDOW',False),
 ('source_refusal','NOT_READY_SOURCE_ACQUISITION',[],'PASS_SCOPED_PROVENANCE','NOT_READY_SOURCE_ACQUISITION',None),
 ('pdf_refusal','NOT_READY_PDF_CONTRACT',[],'PASS_SCOPED_PROVENANCE','NOT_READY_PDF_CONTRACT',None),
 ('missing_stage','PARTIAL_REQUIRED_STAGE',[],'PARTIAL_REQUIRED_STAGE','UNASSESSED',None),
 ('partial_read','READY_FIXED_VIEWS',base[:1],'PARTIAL_READING_WINDOW','UNASSESSED',None),
 ('malformed','READY_FIXED_VIEWS',[{}],'PASS_SCOPED_PROVENANCE','NOT_READY_OBSERVATION_CONTRACT',None)]:
 src=root+'/final_'+name+'_input.json';dest=root+'/final_'+name+'.json';io.write(src,dict(stage=stage,rows=rows))
 t=io.owned([io.WORKER,'-I','-S','-B','-X','utf8','tools/final_E919.py',src,dest],root+'/final_'+name,20);io.write(root+'/final_'+name+'_terminal.json',t)
 assert t['child_ended']and t['returncode']==0 and not t['timeout'];a=io.read(dest)
 assert a['P0']==wantP0 and a['P1']==wantP1 and a['prediction_pass']is want and a['limitations']['human_visual_semantics_not_independently_certified']
 fresh.append(name)
controls=[]
for name,code,limit in [('success','print(1)',5),('failure','raise SystemExit(7)',5),('timeout','import time;time.sleep(5)',.1)]:
 t=io.owned([io.WORKER,'-I','-S','-B','-c',code],root+'/control_'+name,limit);io.write(root+'/control_'+name+'_terminal.json',t)
 assert t['child_ended']and t['timeout']==(name=='timeout')and(t['returncode']==0)==(name=='success');controls.append(name)
io.write(io.BASE+'/qualification.json',dict(utc=io.now(),status='PASS',owned_only=True,network_requests=0,capture_cases=http,full_pipeline_cases=pipelines,
 claim_cases=claimcases,fresh_final_entries=fresh,process_controls=controls,PNG_positive_and_dimensions_and_reference_CRC_checked=True,
 Pillow_CRC_behavior_not_claimed_equal_to_chunk_reference=True,no_actual_source_page_PDF_or_pixel_read=True))
print('E919 owned capture/PDF/render/PNG/claim/full-final/failure/deadline checks PASS; no request or actual view.')
