from pathlib import Path
import sys,copy,ast
from io import BytesIO
from email.message import Message
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E951_io as io
from tools.E951_text_A import derive as A
from tools.E951_text_B import derive as B
from tools.E951_headers import gate as H
from tools.E951_headers_reference import gate as J
from tools.E951_request import capture,body
from tools.E951_driver import run,review,request_partial
for p in (R/'tools').glob('*E951*.py'):ast.parse(p.read_text('utf8'))
q=io.BASE+'/qualification/v1';io.local(q).mkdir(parents=True,exist_ok=False);r=io.read(io.REG);title=r['target_title'];names=r['target_author_literals'];prefix='\n'.join([title]+names+['Owned abstract.'])+'\n';text=prefix+'I. INTRODUCTION\nOWNED FOLLOWING BODY';cases=[]
def case(name,t,ready=True,pred=True):
 x=A(t,title,names);y=B(t,title,names);assert x==y,name;assert x['ready']is ready,name
 if ready:assert x['features']['prediction_pass']is pred,name
 else:assert x['prefix']is None and x['features']is None,name
 cases.append(dict(name=name,ready=ready,prediction_pass=pred if ready else None));return x
assert case('positive',text)['prefix']==prefix
case('case_whitespace',text.upper().replace(' ','\u00a0'));case('missing_title',text.replace(title,'Different'),True,False)
for name in names:case('missing_'+name,text.replace(name,'Different'),True,False)
case('punctuation_not_repaired',text.replace('GRPOLY-DB','GRPOLYDB'),True,False)
for label,t in [('missing_heading',prefix),('nonstring',7),('empty_prefix','I. INTRODUCTION\nBody'),('surrogate','\ud800'+text),('longtext',text+'x'*20000),('longprefix','x'*4097+'\nI. INTRODUCTION\nBody')]:case(label,t,False)
for separator in ['\n','\r','\r\n','\v','\f','\x1c','\x1d','\x1e','\x85','\u2028','\u2029']:
 case('line_boundary_'+repr(separator),separator.join([title]+names+['I. INTRODUCTION','Owned']))
case('heading_at_EOF',prefix+'I. INTRODUCTION');case('first_heading_wins','Different\nI. INTRODUCTION\n'+text,True,False)
for n,ready in [(4095,True),(4096,False)]:case('prefix_boundary_'+str(n),'x'*n+'\nI. INTRODUCTION',ready,False)
from tools.E951_outline_A import project as OA
from tools.E951_outline_B import project as OB
outlinecases=[]
def outline_case(name,pages,pred=False,refused=False):
 result=[]
 for f in [OA,OB]:
  try:v=f(pages);status='COMPLETE'
  except(ValueError,TypeError,UnicodeError,OverflowError,RecursionError):v=None;status='REFUSED'
  result.append((status,v))
 assert result[0]==result[1],name;assert(result[0][0]=='REFUSED')is refused,name
 if not refused:assert result[0][1]['prediction_pass']is pred,name
 outlinecases.append(dict(name=name,status=result[0][0],prediction_pass=pred if not refused else None));return result[0][1]
def one(text):return [text,'','','','']
v=outline_case('positive',one('I. INTRODUCTION\nII. DATABASE\n'),True);assert v['selected_key']==dict(PDF_page=1,Roman='II',derived_title='database')
for roman in ['I','II','III','IV','V','VI','VII','VIII','IX','X','XI','XII','XIII','XIV','XV','XVI','XVII','XVIII','XIX','XX']:outline_case('roman_'+roman,one(roman+'. ANNOTATION'),True)
for heading in [' I .\tGROUND TRUTH \n','\u00a0II.DATABASE\u00a0','III. ANNOTATION MEASURES','IV. ANNOTATION (A/B & C), 12: METHODS-TEST'] :outline_case('literal_'+repr(heading),one(heading),True)
for name,line in [('mixedcase','II. Dataset'),('noRoman','2. DATABASE'),('invalidRoman','IIV. DATABASE'),('XXI','XXI. DATABASE'),('Roman_internalspace','I I. DATABASE'),('lowerRoman','ii. DATABASE'),('Unicode','II. DÁTASET'),('querypunct','II. DATABASE?'),('underscore','II. DATA_SET'),('first_digit','II. 2 DATABASE'),('semicolon','II. DATABASE;'),('interiorNBSP','II.\u00a0DATABASE'),('onechar','II. A')]:outline_case(name,one(line))
outline_case('no_keyword',one('I. INTRODUCTION\nII. METHODS'));outline_case('empty',['']*5)
v=outline_case('first_order',['I. ANNOTATION','','II. DATABASE','','V. GROUND TRUTH'],True);assert v['selected_key']['PDF_page']==1 and v['selected_occurrence_index']==0
v=outline_case('repeated_alias',one('II. DATABASE\nII. DATABASE\n'),True);assert len(v['headings'])==2 and v['candidate_indices']==[0,1]
for separator in ['\n','\r','\r\n','\v','\f','\x1c','\x1d','\x1e','\x85','\u2028','\u2029']:
 v=outline_case('lines_'+repr(separator),one('Owned'+separator+'II. DATABASE'+separator),True);row=v['headings'][0];assert row['raw_line']=='II. DATABASE'+separator and row['start']==len('Owned'+separator)
title='ANNOTATION'+'A'*130;outline_case('title140',one('XX. '+title),True);outline_case('title141',one('XX. '+title+'A'))
outline_case('trim160',one('XX.'+' '*17+title),True);outline_case('trim161',one('XX.'+' '*18+title))
outline_case('8perpage',one('I. ANNOTATION\n'*8),True);outline_case('9perpage',one('I. ANNOTATION\n'*9),None,True)
outline_case('12total',['I. ANNOTATION\n'*8,'II. DATABASE\n'*4,'','',''],True);outline_case('13total',['I. ANNOTATION\n'*8,'II. DATABASE\n'*5,'','',''],None,True)
heading='I. ANNOTATION\n';text='x'*(20000-len(heading)-1)+'\n'+heading;assert len(text)==20000;outline_case('20000scalars',one(text),True);outline_case('20001scalars',one(text+'x'),None,True)
for name,pages in [('surrogate',one('\ud800')),('nonstring',[0,'','','','']),('zeropages',[]),('sevenpages',['']*7),('tuple',tuple(['']*5))]:outline_case(name,pages,None,True)
outline_case('onepage',['II. DATABASE'],True)
outline_case('sixpages_valid',['II. GRPOLY-DB']+['']*5,True)

headercases=[];base=dict(status=200,resolved_url=io.URL,headers=[['Content-Type','application/pdf'],['Content-Encoding','identity']],parsed_not_wire_octets=True)
def header(name,mutate=None,want=True):
 p=copy.deepcopy(base)
 if mutate:mutate(p)
 a=H(p);assert a==J(p)and a['eligible']is want,name;headercases.append(dict(name=name,eligible=want))
header('positive');header('uppercase',lambda p:p['headers'].__setitem__(0,['Content-Type',' APPLICATION/PDF ']))
for name,change in [('redirect',lambda p:p.update(status=302)),('URL',lambda p:p.update(resolved_url=io.URL+'x')),('boolstatus',lambda p:p.update(status=True)),('duplicate',lambda p:p['headers'].append(p['headers'][0])),('JSON',lambda p:p['headers'].__setitem__(0,['Content-Type','application/json'])),('charset',lambda p:p['headers'].__setitem__(0,['Content-Type','application/pdf;charset=UTF-8'])),('gzip',lambda p:p['headers'].__setitem__(1,['Content-Encoding','gzip'])),('lengthcap',lambda p:p['headers'].append(['Content-Length',str(io.CAP+1)])),('lengthspace',lambda p:p['headers'].append(['Content-Length',' 1'])),('lengthUnicode',lambda p:p['headers'].append(['Content-Length','١'])),('lengthdigits',lambda p:p['headers'].append(['Content-Length','1'*21])),('TE_length',lambda p:p['headers'].extend([['Transfer-Encoding','chunked'],['Content-Length','1']])),('CRLF',lambda p:p['headers'].append(['Owned','a\rb'])),('rowcap',lambda p:p['headers'].extend([['X'+str(i),'v']for i in range(255)]))]:header(name,change,False)
header('chunked',lambda p:p['headers'].append(['Transfer-Encoding','chunked']));header('length_zero',lambda p:p['headers'].append(['Content-Length','0']))
class Response(BytesIO):
 def __init__(self,b,mime='application/pdf',status=200,length=None):
  super().__init__(b);self.status=status;self.headers=Message();self.headers['Content-Type']=mime;self.headers['Content-Encoding']='identity'
  if length is not None:self.headers['Content-Length']=str(length)
 def geturl(self):return io.URL
captures=[]
def source(name,b,mime='application/pdf',status=200,length=None,fail=False):
 root=q+'/source_'+name;io.local(root).mkdir();raw=root+'/entity.bin'
 def opener():
  if fail:raise OSError('OWNED_HEADERLESS_FAILURE')
  return Response(b,mime,status,length)
 a=capture(opener,root,raw);assert review(root,raw)==a;captures.append(dict(name=name,success=a['success'],retained_bytes=a['retained_entity_bytes']));return root,raw
fixtures=[];entries=[];good=None
for mode,pred,p1 in [('positive',True,'SCOPED_IDENTITY_AND_OUTLINE_POINTER_ONLY'),('negative',False,'ASSESSED_LITERAL_OR_HEADING_PREDICTION_FALSE'),('missing_heading',None,'NOT_READY_TEXT_PREFIX'),('long_prefix',None,'NOT_READY_TEXT_PREFIX'),('encrypted',None,'NOT_READY_PDF_SOURCE_CONTRACT'),('missing_name',False,'ASSESSED_LITERAL_OR_HEADING_PREDICTION_FALSE'),('no_outline',False,'ASSESSED_LITERAL_OR_HEADING_PREDICTION_FALSE'),('one_page',True,'SCOPED_IDENTITY_AND_OUTLINE_POINTER_ONLY'),('seven_pages',None,'NOT_READY_PDF_SOURCE_CONTRACT'),('zero_pages',None,'NOT_READY_PDF_SOURCE_CONTRACT')]:
 path=q+'/'+mode+'.pdf';t=io.owned([io.BUNDLED,'-I','-B','-X','utf8','tools/E951_owned_fixture.py',mode,path],q+'/make_'+mode,20);io.write(q+'/make_'+mode+'_terminal.json',t);assert t['returncode']==0 and t['child_ended']and not t['timeout'];fixtures.append(path)
 root,raw=source(mode,io.local(path).read_bytes());out=q+'/run_'+mode;dest=out+'_final.json';a=run(root,raw,out,dest,synthetic=True);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['P1']==p1 and a['prediction_pass']is pred and a['all_owned_children_ended'],(mode,a['P0'],a['P1']);entries.append(dict(name=mode,final=dest))
 if mode=='positive':good=(root,raw)
for name,b,mime,status,length,fail,p1 in [('invalid_PDF',b'NOT A PDF','application/pdf',200,None,False,'NOT_READY_PDF_SOURCE_CONTRACT'),('headerless',b'','application/pdf',200,None,True,'NOT_READY_SOURCE_ACQUISITION'),('bad_MIME',b'OWNED','text/html',200,None,False,'NOT_READY_SOURCE_METADATA'),('status',b'OWNED','application/pdf',404,None,False,'NOT_READY_SOURCE_METADATA'),('length_mismatch',b'OWNED','application/pdf',200,1,False,'NOT_READY_SOURCE_ENTITY'),('cap',b'x'*(io.CAP+1),'application/pdf',200,None,False,'NOT_READY_SOURCE_ENTITY')]:
 root,raw=source(name,b,mime,status,length,fail);out=q+'/run_'+name;dest=out+'_final.json';a=run(root,raw,out,dest,synthetic=True);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['P1']==p1 and a['prediction_pass']is None and a['all_owned_children_ended'],name;entries.append(dict(name=name,final=dest))
 if name=='headerless':assert not io.local(raw).exists()and list(io.local(out).iterdir())==[]
root,raw=source('declared_length',io.local(fixtures[0]).read_bytes(),length=io.local(fixtures[0]).stat().st_size);a=run(root,raw,q+'/run_declared',q+'/declared_final.json',synthetic=True);assert a['prediction_pass']is True
clock=iter([0.,21.]);dest=io.local(q+'/clock.bin');result={'EOF':False}
try:body(Response(b'OWNED'),dest,dict(declared_length=None),result,clock=lambda:next(clock))
except TimeoutError:assert dest.stat().st_size==0 and result['EOF']is False
else:raise AssertionError('clock')
controls=[]
for role in ['A','B']:
 for kind in ['failure','missing','deadline']:
  out=q+'/control_'+role+'_'+kind;dest=out+'_final.json';a=run(*good,out,dest,synthetic=True,fault_role=role,fault_kind=kind);assert a['P0']=='PARTIAL_REQUIRED_PDF_ACTOR'and a['prediction_pass']is None and a['all_owned_children_ended'];controls.append(dict(role=role,kind=kind,final=dest))
requestcontrols=[]
for kind in ['failure','missing','deadline']:
 stem=q+'/request_'+kind;io.local(stem).mkdir();t=io.owned([io.WORKER,'-I','-S','-B','-X','utf8','tools/E951_control_worker.py',kind],stem+'/actor',.1 if kind=='deadline'else 20);io.write(stem+'/actor_terminal.json',t);assert t['child_ended'];a=request_partial(stem,stem+'/raw_ABSENT.bin',stem+'/final.json',t);assert a['P0']=='PARTIAL_REQUIRED_REQUEST_ACTOR'and a['prediction_pass']is None;requestcontrols.append(stem+'/final.json')
refusals=[]
for name,change in [('boolGET',lambda a:a.update(GET_attempts=True)),('reverse',lambda a:a.update(finished_utc='2000-01-01T00:00:00Z')),('naive',lambda a:a.update(utc='2026-10-21T00:00:00')),('bool_seconds',lambda a:a.update(seconds=True))]:
 d=q+'/receipt_'+name;io.local(d).mkdir();a=io.read(good[0]+'/acquisition.json');change(a);io.write(d+'/acquisition.json',a)
 try:review(d,good[1])
 except(AssertionError,ValueError):refusals.append(name)
 else:raise AssertionError(name)
io.write(io.BASE+'/qualification.json',dict(utc=io.now(),status='PASS',pure_text_cases=cases,pure_outline_cases=outlinecases,header_cases=headercases,owned_PDF_fixtures=fixtures,capture_cases=captures,fresh_full_final_entries=entries,declared_length_positive_final=q+'/declared_final.json',real_PDF_partial_controls_BOTH_positions=controls,real_request_partial_controls=requestcontrols,receipt_refusals=refusals,headerless_completefailure_and_bodyclock_pass=True,positive_input_root=good[0],positive_input_raw=good[1],all_owned_children_ended=True,network_requests=0,no_actual_source_or_pixel_processing=True))
print('E951 owned composite identity/outline/header/capture/fullfinal and both processposition checks PASS; no source.')
