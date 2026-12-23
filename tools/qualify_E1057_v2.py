from pathlib import Path
import sys,hashlib,json,re,urllib.error,http.client,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1057_io_v2 as io
from tools.E1057_transport import acquire,headers_ok,NoFollow
from tools.E1057_projection_A import inspect as A
from tools.E1057_projection_B import inspect as B
from tools.E1057_driver_v2 import run
s=io.read(io.SPEC);Q=io.BASE+'/qualification/v2';io.local(Q).mkdir(parents=True,exist_ok=False);cases=[]

def check(name,condition):
 assert condition,name
 cases.append(name)

class Headers:
 def __init__(self,pairs):self.pairs=pairs
 def items(self):return self.pairs
class Response:
 def __init__(self,raw=b'abc',headers=None,status=200,url=None,fail=False,partial=False):
  self.raw=raw;self.headers=Headers(headers if headers is not None else [('Content-Type','application/atom+xml')]);self.code=status;self.url=url or s['url'];self.offset=0;self.calls=0;self.closed=False;self.fail=fail;self.partial=partial
 def geturl(self):return self.url
 def read(self,n):
  self.calls+=1
  if self.fail and self.calls==2:raise OSError('OWNED')
  if self.partial:raise http.client.IncompleteRead(b'ab',3)
  val=self.raw[self.offset:self.offset+n];self.offset+=len(val);return val
 def close(self):self.closed=True
class Opener:
 def __init__(self,response,fail=False):self.response=response;self.calls=0;self.fail=fail
 def open(self,req,timeout):
  self.calls+=1;assert req.full_url==s['url']and req.get_method()=='GET'and timeout==10
  assert req.get_header('Accept')==s['Accept']and req.get_header('Accept-encoding')=='identity'and req.get_header('User-agent')==s['User_Agent']
  if self.fail:raise TimeoutError('OWNED PRIVATE ERROR')
  return self.response

def transport(name,response,spec=s,expect='COMPLETE',reads=None,clock=lambda:0):
 op=Opener(response);m,b=acquire(spec,op,clock);check(name,m['body_status']==expect and op.calls==1 and response.closed and(reads is None or response.calls==reads)and m['explicit_read_calls']==response.calls)
 if b is not None:check(name+'_identity',m['observed_body_bytes']==len(b)and m['body_SHA256']==hashlib.sha256(b).hexdigest())
 else:check(name+'_no_body',m['observed_body_bytes']==0)
 return m,b

base=[('Content-Type','application/atom+xml')]
for i,h in enumerate([[],base*2,[('Content-Type','text/html')],[('Content-Type','application/xml; charset=latin1')],[('Content-Type','application/xml; charset=utf8; charset=utf8')],base+[('Content-Encoding','gzip')],base+[('Content-Encoding','identity'),('Content-Encoding','identity')],base+[('Content-Length','131073')],base+[('Content-Length','-1')],base+[('Content-Length','+3')],base+[('Content-Length','3,3')],base+[('Content-Length','3'),('Content-Length','3')]]):transport('header_refusal_'+str(i),Response(headers=h),expect='HEADER_OR_STATUS_REFUSAL',reads=0)
for status in [301,302,303,307,308,404,500,503]:transport('status_'+str(status),Response(status=status),expect='HEADER_OR_STATUS_REFUSAL',reads=0)
transport('reported_url_mismatch',Response(url='https://example.invalid/'),expect='HEADER_OR_STATUS_REFUSAL',reads=0)
for mime in s['accepted_MIME']:
 transport('MIME_'+mime,Response(headers=[('Content-Type',mime+'; charset="UTF-8"'),('Content-Length','3')]))
transport('identity_encoding',Response(headers=base+[('Content-Encoding','identity')]))
transport('empty_entity',Response(b''),reads=1)
transport('length_mismatch',Response(headers=base+[('Content-Length','2')]),expect='LENGTH_MISMATCH')
small=dict(s,body_cap=3)
transport('exact_cap',Response(),small,reads=2)
m,b=transport('over_cap',Response(b'abcd'),small,expect='OVER_CAP',reads=1);check('probe_preserved',b==b'abcd'and not m['EOF'])
transport('partial_error',Response(b'x'*9000,fail=True),expect='BODY_ERROR',reads=2)
m,b=transport('incomplete_read_payload',Response(partial=True),expect='BODY_ERROR',reads=1);check('exception_partial_preserved',b==b'ab')
ticks=iter([0,31]);transport('body_deadline',Response(),expect='DEADLINE',reads=0,clock=lambda:next(ticks))
op=Opener(None,fail=True);m,b=acquire(s,op);check('transport_error',m['body_status']=='TRANSPORT_ERROR'and b is None and op.calls==1 and m['explicit_read_calls']==0)
check('redirect_handler',NoFollow().redirect_request(None,None,302,None,None,'https://example.invalid/')is None)

def record(title=None,author=None,ident=None,published='2026-07-28T00:00:00Z',updated='2026-09-21T12:34:56Z'):
 from xml.sax.saxutils import escape
 return ('<entry><id>'+escape(ident or s['expected_IDs'][0])+'</id><title>'+escape(title if title is not None else s['expected_title'])+'</title><author><name>'+escape(author if author is not None else s['expected_author'])+'</name></author><published>'+published+'</published><updated>'+updated+'</updated><summary>OWNED_SOURCE_CANARY_NOT_PUBLIC https://example.invalid/</summary></entry>')
def feed(entry,pre=''):return(pre+'<feed xmlns="http://www.w3.org/2005/Atom">'+entry+'</feed>').encode('utf8')
valid=feed(record());expected=dict(status='NORMAL_RECORD',entry_count=1,primary=True,fields=dict(id=s['expected_IDs'][0],title=s['expected_title'],authors=[s['expected_author']],published='2026-07-28T00:00:00Z',updated='2026-09-21T12:34:56Z'),identity=dict(ID=True,title=True,authors=True),dates=dict(published=dict(UTC='2026-07-28T00:00:00Z',day_equals_prior=True),updated=dict(UTC='2026-09-21T12:34:56Z',day_equals_prior=False)))
xmls=[]
def project(name,raw,wanted='NORMAL_RECORD',primary=True):
 vals=[]
 for fun in [A,B]:
  try:val=fun(raw,s)
  except Exception:val=None
  vals.append(val)
 check(name,vals[0]==vals[1]and((vals[0]is None)if wanted is None else(vals[0]is not None and vals[0]['status']==wanted and vals[0]['primary']is primary)))
 p=Q+'/'+str(len(xmls))+'_owned.xml';io.local(p).open('xb').write(raw);xmls.append((name,p,wanted,primary));return vals[0]
check('exact_positive_full_ledger',project('positive',valid)==expected)
project('empty',feed(''),'EMPTY_FEED',False)
project('HTTPS_ID',feed(record(ident=s['expected_IDs'][1])))
project('different_version',feed(record(ident='http://arxiv.org/abs/2609.20835v2')),primary=False)
project('different_title',feed(record(title='Different')),primary=False)
project('different_author',feed(record(author='Different')),primary=False)
project('casefold_whitespace',feed(record(title=' \t'+s['expected_title'].upper().replace(' ','\u2003')+'\n',author=' NICOLAS\tTURENNE ')))
project('service_error',feed('<entry><id>http://arxiv.org/api/errors#OWNED_PRIVATE</id></entry>'),'SERVICE_ERROR',None)
project('BOM_preserved',b'\xef\xbb\xbf'+valid)
project('UTF8_declaration',feed(record(),pre='<?xml version="1.0" encoding="UTF-8"?>'))
project('prefix_namespace',valid.replace(b'<feed xmlns=',b'<a:feed xmlns:a=').replace(b'</feed>',b'</a:feed>').replace(b'<entry>',b'<a:entry xmlns="http://www.w3.org/2005/Atom">').replace(b'</entry>',b'</a:entry>'))
for name,raw in [
 ('invalid_UTF8',valid+b'\xff'),('NUL',valid+b'\x00'),('DTD',b'<!DOCTYPE feed>'+valid),('ENTITY',b'<!DOCTYPE feed [<!ENTITY x "OWNED">]>'+valid),('bad_decl',feed(record(),pre='<?xml version="1.0" encoding="ISO-8859-1"?>')),('nonfeed',b'<root/>'),('two_roots',valid+valid),('truncated',valid[:-1]),('two_entries',feed(record()+record())),('nested_entry',feed('<extra>'+record()+'</extra>')),('nested_feed',feed('<feed/>')),('nested_title',feed(record().replace('<title>','<title><b>').replace('</title>','</b></title>'))),('duplicate_ID',feed(record().replace('</id>','</id><id>x</id>'))),('missing_title',feed(re.sub('<title>.*?</title>','',record()))),('empty_title',feed(record(title=''))),('whitespace_title',feed(record(title=' \n\t'))),('title_cap',feed(record(title='x'*1025))),('ID_cap',feed(record(ident='x'*257))),('unversioned_ID',feed(record(ident='http://arxiv.org/abs/2609.20835'))),('junk_ID',feed(record(ident='http://arxiv.org/abs/2609.20835v1#x'))),('no_author',feed(re.sub('<author>.*?</author>','',record()))),('duplicate_name',feed(record().replace('</name>','</name><name>x</name>'))),('author_cap',feed(record(author='x'*129))),('too_many_authors',feed(record().replace('</author>','</author>'+('<author><name>x</name></author>'*8)))),('missing_date',feed(re.sub('<published>.*?</published>','',record()))),('bad_calendar',feed(record(published='2026-02-30T00:00:00Z'))),('bad_hour',feed(record(updated='2026-09-21T24:00:00Z'))),('leap_second',feed(record(updated='2026-09-21T12:34:60Z'))),('no_Z',feed(record(updated='2026-09-21T12:34:56+00:00'))),('lower_t',feed(record(updated='2026-09-21t12:34:56Z'))),('unicode_digits',feed(record(updated='２０２６-09-21T12:34:56Z'))),('depth_over',feed('<x>'*32+'</x>'*32)),('elements_over',feed('<x/>'*4096))]:project(name,raw,None,None)
project('title_exact_cap',feed(record(title='x'*1024)),primary=False)
project('author_exact_cap',feed(record(author='x'*128)),primary=False)
project('depth_exact',feed('<x>'*31+'</x>'*31),'EMPTY_FEED',False)
project('elements_exact',feed('<x/>'*4095),'EMPTY_FEED',False)
project('entity_derivative',feed(record(title='A & B')),primary=False)

# Full independent actor processes for every XML class, with faults in either position.
def flow(name,source,wanted,primary,faults=None):
 stem=Q+'/flow_'+str(len(cases));data=io.local(source).read_bytes();p=stem+'_config.json';io.write(p,dict(source=source,source_bytes=len(data),source_SHA256=io.sha(source),faults=faults or {}));a=run(p,stem,True);io.write(stem+'_audit.json',a)
 if faults:
  f=list(faults.values())[0];ok=(a['P0']!='PASS_SCOPED_PROVENANCE')if f!='disagreement'else a['status']=='WITNESS_DISAGREEMENT'and a['primary']is None
 else:ok=a['P0']=='PASS_SCOPED_PROVENANCE'and a['status']==('XML_CONTRACT_REFUSAL'if wanted is None else wanted)and a['primary']is primary
 check('flow_'+name,ok);return a
for name,p,w,forecast in xmls:flow(name,p,w,forecast)
for role in ['A','B']:
 for fault in ['failure','missing','deadline','disagreement','ledger_missing','ledger_mutation','ledger_truncation','input_mutation']:
  p=Q+'/fault_'+role+'_'+fault+'.xml';io.local(p).open('xb').write(valid);flow(role+'_'+fault,p,None,None,{role:fault})
for a in [dict(P0='PASS_SCOPED_PROVENANCE',status=x['status'],primary=x['primary'],projection=x)for x in [expected,A(feed(''),s),A(feed('<entry><id>http://arxiv.org/api/errors</id></entry>'),s)]]+[dict(P0='PASS_SCOPED_PROVENANCE',status='XML_CONTRACT_REFUSAL',primary=None,projection=None)]:
 raw=io.render(a);check('summary_no_source_text_'+a['status'],len(raw)<=2048 and b'OWNED_SOURCE_CANARY'not in raw and s['expected_title'].encode()not in raw and s['expected_author'].encode()not in raw and b'api/errors'not in raw);ret=dict(exit_code=0,output=raw.decode('ascii'));check('whole_return_'+a['status'],io.exact_return(ret,raw))
 for change in [dict(exit_code=1),dict(output=raw.decode('ascii')[:-1]),dict(session_id=123)]:
  try:io.exact_return(dict(ret,**change),raw);ok=False
  except Exception:ok=True
  check('refuse_inexact_return_'+a['status']+str(list(change)),ok)
io.storage();paths=[p.relative_to(R).as_posix()for p in io.local(Q).rglob('*')if p.is_file()]+[p.relative_to(R).as_posix()for p in(R/'tools').glob('*E1057*.py')];io.write('data/metadata/E1057_qualification_v2.json',dict(utc=io.now(),status='PASS',checks=len(cases),cases=cases,bindings={p:io.sha(p)for p in paths},owned_XML_only=True,actual_network_calls=0,all_owned_children_ended=True));print('E1057 owned transport/XML/full-process qualification PASS; '+str(len(cases))+' checks, no actual source request.')
