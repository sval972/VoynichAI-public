"""Owned metadata and complete entry tests before any item access."""
from pathlib import Path
import sys,copy,json,hashlib
from io import BytesIO
from email.message import Message
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E906_io import write,read,sha,local,BASE,now
from tools.E906_producer import normalize as A
from tools.E906_reference import normalize as B
from tools.E906_pipeline import child
from tools.E906_request import capture
from tools.E906_seed import CAP,URL
from tools.E906_reader import render
Q=BASE+'/qualification/v2';local(Q).mkdir(parents=True,exist_ok=False)
def file(name='owned.pdf'):
 return dict(name=name,source='original',format='Image Container PDF',size='1234',md5='a'*32,sha1='b'*40)
def fixture():
 return dict(metadata=dict(identifier='americanmedicina00mill',title='American medicinal plants',creator='Millspaugh, Charles'),files=[file()],files_count=1)
cases=[]
def test(name,v,valid=True,reason=None,selected=0,check=None):
 b=v if isinstance(v,bytes)else json.dumps(v,ensure_ascii=True).encode('ascii')
 out=[]
 for fn in (A,B):
  try:out.append((True,fn(b)))
  except (ValueError,UnicodeError,RecursionError,OverflowError,TypeError):out.append((False,None))
 assert out[0]==out[1],name
 assert out[0][0]==valid,name
 if valid:
  m=out[0][1];choice=m['selected_original_PDF']
  assert (choice['index']if choice else None)==selected,name
  if reason:assert m['PDF_descriptors'][0]['reason']==reason,name
  if check:check(m)
 cases.append(dict(name=name,valid_expected=valid,pass_=True))
def variant(name,mutate,**kw):
 x=fixture();mutate(x);test(name,x,**kw)
test('base',fixture())
variant('null_vs_missing',lambda x:x['metadata'].update(volume=None,rights='UNKNOWN_MISSING_FIELD'),check=lambda m: (
 m['metadata']['volume']=={'present':True,'value':None}and m['metadata']['year']=={'present':False}and m['metadata']['rights']=={'present':True,'value':'UNKNOWN_MISSING_FIELD'})or (_ for _ in ()).throw(AssertionError()))
variant('every_unknown_field',lambda x:(x.update(server='synthetic.invalid'),x['metadata'].update(other='kept'),x['files'][0].update(other=None)),check=lambda m:(m['root']['server']['value']=='synthetic.invalid'and m['metadata']['other']['value']=='kept'and m['files'][0]['fields']['other']['value']is None)or (_ for _ in ()).throw(AssertionError()))
variant('field_limit',lambda x:x['metadata'].update(description='x'*4097),check=lambda m:'omitted'in m['metadata']['description']or (_ for _ in ()).throw(AssertionError()))
for key,val in [('identifier','wrong'),('title','American-medicinal-plants'),('creator','NotMillspaugh'),('title',True),('creator',[]),('title',['x']*11),('creator',['x'*2049])]:
 variant('bad_identity_'+key+str(len(cases)),lambda x,k=key,v=val:x['metadata'].__setitem__(k,v),valid=False)
for title in ['AMERICAN\tMEDICINAL\nPLANTS','American medicinal plants; owned', ['American','medicinal plants']]:
 variant('title_'+str(len(cases)),lambda x,v=title:x['metadata'].__setitem__('title',v))
variant('unicode_casefold',lambda x:x['metadata'].__setitem__('creator','Millſpaugh'))
for where in ['root','metadata']:
 for key in ['is_dark','is_restricted','access-restricted-item','restricted']:
  for value in [True,'true','yes',1,[],{},'unknown',False,None,0,'0','FALSE','']:
   expected=not(value is None or value is False or type(value)is int and value==0 or type(value)is str and value.lower()in ['','0','false'])
   variant('restriction_'+where+'_'+key+'_'+str(len(cases)),lambda x,w=where,k=key,v=value:(x if w=='root'else x['metadata']).__setitem__(k,v),selected=None if expected else 0,reason='SOURCE_RESTRICTION_REPORTED_OR_AMBIGUOUS'if expected else None)
for key in ['private','restricted']:
 for val in [True,'true','unknown',{},False,None,0,'FALSE']:
  block=val in [True,'true','unknown']or type(val)is dict
  variant('file_restriction_'+str(len(cases)),lambda x,k=key,v=val:x['files'][0].__setitem__(k,v),selected=None if block else 0)
for value in [True,False,0,-1,268435457,'268435457','1e3',' 1','1.0','١٢','',None,1.0]:
 variant('size_bad_'+str(len(cases)),lambda x,v=value:x['files'][0].__setitem__('size',v),selected=None,reason='SIZE_NOT_QUALIFIED_OR_OVER_CAP')
for value in [1,'1',268435456,'000268435456','0'*10000+'1']:
 variant('size_good_'+str(len(cases)),lambda x,v=value:x['files'][0].__setitem__('size',v))
for k,v,why in [('name','../x.pdf','UNSAFE_OR_NONPDF_BASENAME'),('name','a b.pdf','UNSAFE_OR_NONPDF_BASENAME'),('name','a'*157+'.pdf','UNSAFE_OR_NONPDF_BASENAME'),('name','é.pdf','UNSAFE_OR_NONPDF_BASENAME'),('source','derivative','NOT_ORIGINAL'),('format','PDF','FORMAT_NOT_QUALIFIED'),('md5','A'*32,'MD5_NOT_QUALIFIED'),('sha1','c'*39,'SHA1_NOT_QUALIFIED')]:
 variant('descriptor_'+str(len(cases)),lambda x,k=k,v=v:x['files'][0].__setitem__(k,v),selected=None,reason=why)
variant('first_eligible_order',lambda x:(x.update(files=[dict(file('first.pdf'),source='derivative'),file('z.pdf'),file('a.pdf')],files_count=3)),selected=1)
variant('null_error_okay',lambda x:x.update(error=None))
for mut in [lambda x:x.update(error='denied'),lambda x:x.update(files=[]),lambda x:x.update(files_count=True),lambda x:x.update(files_count=2),lambda x:x.update(files=[file(),file()],files_count=2),lambda x:x['files'][0].update(name=''),lambda x:x.update(files=[None]),lambda x:x.update(metadata=None),lambda x:x.update(files=[file(str(i)+'.pdf')for i in range(17)],files_count=17),lambda x:x.update(files=[dict(name=str(i)+'_scandata.xml')for i in range(17)],files_count=17)]:
 variant('schema_bad_'+str(len(cases)),mut,valid=False)
for raw in [b'{"metadata":{},"metadata":{}}',b'NaN',b'Infinity',b'"\\ud800"',b'{} garbage',b'\xff',b'[]',b'null']:
 test('json_bad_'+str(len(cases)),raw,valid=False)
http=[]
class Response(BytesIO):
 def __init__(self,b,status=200,resolved=URL,mime='application/json',enc='identity',length=None):
  super().__init__(b);self.status=status;self.url=resolved;self.headers=Message();self.headers['Content-Type']=mime;self.headers['Content-Encoding']=enc
  if length is not None:self.headers['Content-Length']=str(length)
 def geturl(self):return self.url
for idx,(resp,ok)in enumerate([(Response(b'{}',length=2),True),(Response(b'{}'),True),(Response(b'{}',status=201),False),(Response(b'{}',resolved=URL+'/'),False),(Response(b'{}',mime='text/html'),False),(Response(b'{}',enc='gzip'),False),(Response(b'{}',length=3),False),(Response(b'',length=CAP+1),False),(Response(b'x'*(CAP+1)),False)]):
 d=local(Q+'/capture'+str(idx)+'.bin');result={'success':False,'EOF':False}
 try:capture(resp,d,result);got=True
 except (ValueError,TimeoutError):got=False
 assert got==ok
 http.append(dict(index=idx,expected_success=ok,pass_=True))
fresh=[]
for typ,v in [('good',fixture()),('bad',dict(error='owned'))]:
 source=Q+'/'+typ+'.bin';local(source).write_bytes(json.dumps(v).encode('ascii'))
 for role in ['producer','reference']:
  dest=Q+'/'+typ+'_'+role+'.json';a=child('tools/E906_extract.py',[role,source,dest],10,Q+'/'+typ+'_'+role+'_process')
  assert a['returncode']==0 and a['reaped']and not a['timed_out']
  out=read(dest);assert out['status']==('SELECTED_ITEM_METADATA_ONLY'if typ=='good'else'NOT_READY')
  assert out['entity_SHA256']==sha(source);fresh.append(a)
controllers=[]
for mode,t,expected in [('success',5,0),('failure',5,7),('timeout',0.1,None)]:
 a=child('tools/E906_owned_child.py',[mode],t,Q+'/controller_'+mode)
 assert a['reaped']and (a['timed_out']if expected is None else not a['timed_out']and a['returncode']==expected)
 controllers.append(a)
m=A(json.dumps(fixture()).encode('ascii'));small=render(dict(P0='PASS_SCOPED_PROVENANCE',P1='SELECTED_ITEM_METADATA_ONLY',metadata=m))
assert len(small)<=18000 and small.isascii()
large=copy.deepcopy(m)
for k in large['metadata']:large['metadata'][k]={'present':True,'value':'x'*4096}
large['PDF_descriptors']=[large['PDF_descriptors'][0]]*16
large['scandata_descriptors']=[large['files'][0]]*16
try:large_view=render({'metadata':large});render_mode='BOUNDED_RENDER';assert len(large_view)<=18000
except ValueError:render_mode='REFUSED_OVERSIZED_ORIGINAL_NO_SHORTENING'
write(BASE+'/qualification.json',dict(utc=now(),status='PASS',source_free_no_network=True,
 normalizer_cases=cases,HTTP_capture_cases=http,fresh_processes=fresh,owned_controller_cases=controllers,
 renderer_small_scalars=len(small),renderer_large_behavior=render_mode,
 no_actual_source_body_or_request=True))
print('E906 owned qualification PASS; actual metadata not accessed.')
