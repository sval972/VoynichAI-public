from pathlib import Path
import sys,json,copy,urllib.error,http.client
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1063_io as io
from tools.E1063_projection_A import inspect as A
from tools.E1063_projection_B import inspect as B
from tools.E1057_transport import acquire,NoFollow
from tools.E1063_driver import run
root=io.BASE+'/qualification/v2';io.local(root).mkdir(parents=True,exist_ok=False);s=io.read(io.SPEC);checks=0
class Headers:
 def __init__(self,pairs):self.pairs=pairs
 def items(self):return self.pairs
class Response:
 def __init__(self,body=b'{}',headers=None,status=200,url=None,error=None):self.payload=body;self.headers=Headers(headers if headers is not None else[('Content-Type','application/json')]);self.code=status;self.url=s['url']if url is None else url;self.reads=0;self.closed=False;self.error=error
 def geturl(self):return self.url
 def close(self):self.closed=True
 def read(self,n):
  self.reads+=1
  if self.error:raise self.error
  data=self.payload[:n];self.payload=self.payload[n:];return data
class Opener:
 def __init__(self,response):self.response=response;self.calls=0
 def open(self,request,timeout):
  self.calls+=1;assert request.full_url==s['url']and request.get_method()=='GET'and timeout==10
  if isinstance(self.response,Exception):raise self.response
  return self.response
def transport(response,want,reads=None,clock=lambda:0):
 global checks
 opener=Opener(response);m,b=acquire(s,opener,clock);assert opener.calls==m['logical_open_calls']==1 and m['body_status']==want
 if reads is not None:assert m['explicit_read_calls']==reads
 if not isinstance(response,Exception):assert response.closed and response.reads==m['explicit_read_calls']
 if b is not None:assert len(b)<=s['body_cap']+1
 checks+=1;return m,b
assert NoFollow().redirect_request(None,None,302,'OWNED',{},'https://other.example/')is None;checks+=1
for status in [301,302,303,307,308,400,403,404,429,500,503]:transport(Response(status=status),'HEADER_OR_STATUS_REFUSAL',0)
for h in [[],[('Content-Type','text/html')],[('Content-Type','application/json; charset=latin1')],[('Content-Type','application/json; charset=utf8; charset=utf8')],[('Content-Type','application/json')]*2,[('Content-Type','application/json'),('Content-Encoding','gzip')],[('Content-Type','application/json'),('Content-Length','524289')],[('Content-Type','application/json'),('Content-Length','-1')],[('Content-Type','application/json'),('Content-Length','2'),('Content-Length','2')],[('Content-Type','application/json'),('Content-Encoding','identity'),('Content-Encoding','identity')]]:transport(Response(headers=h),'HEADER_OR_STATUS_REFUSAL',0)
transport(Response(url='https://other.example/'),'HEADER_OR_STATUS_REFUSAL',0)
for n in [0,1,8191,8192,8193,524288]:
 m,b=transport(Response(body=b'x'*n),'COMPLETE');assert b==b'x'*n and m['EOF'];checks+=1
m,b=transport(Response(body=b'x'*524289),'OVER_CAP');assert len(b)==524289 and not m['EOF'];checks+=1
transport(Response(body=b'ab',headers=[('Content-Type','application/json'),('Content-Length','3')]),'LENGTH_MISMATCH')
transport(Response(error=OSError('OWNED')),'BODY_ERROR')
transport(Response(error=http.client.IncompleteRead(b'OWNED',20)),'BODY_ERROR')
transport(urllib.error.URLError('OWNED'),'TRANSPORT_ERROR',0)
ticks=iter([0,21]);transport(Response(),'DEADLINE',0,lambda:next(ticks))
def item(title='Voynich manuscript study',doi='10.1234/Owned-1',type='journal-article'):
 return{'DOI':doi,'title':[title],'issued':{'date-parts':[[2026,10,23]]},'type':type,'author':[{'given':'Owned','family':'Reader','sequence':'first'}],'URL':'https://doi.org/'+doi}
def doc(items):return dict(status='ok',**{'message-type':'work-list'},message=dict(items=items))
fixtures=[]
def test(name,value,primary=True,bad=False,raw=None):
 global checks
 data=json.dumps(value,ensure_ascii=True,separators=(',',':')).encode('ascii')if raw is None else raw;path=root+'/fixture_'+str(len(fixtures))+'.json';io.local(path).open('xb').write(data);fixtures.append(path);values=[]
 for f in [A,B]:
  try:p=f(data,s)
  except Exception:p='REFUSED'
  values.append(p)
 assert values[0]==values[1]and(values[0]=='REFUSED')==bad,name
 if not bad:assert values[0]['primary']is primary,name
 checks+=1;return values[0]
test('base',doc([item()]));test('empty',doc([]),False)
for title,want in [('VOYNICH',True),('éVoynich',True),('_Voynich_',True),('Voynichian',False),('xVoynich',False),('Voynİch',False),('voynich',True),('No topic',False)]:test('title',doc([item(title)]),want)
for doi,want in [('10.1234/a',True),('10.123456789/a',True),('10.123/a',False),('10.1234567890/a',False),('10.1234/a?x',False),('10.1234/a#x',False),('10.1234/a%20x',False),('10.1234/aé',False),('10.1234/a/b:0(1);+x',True),('10.１２３４/a',False)]:test('doi',doc([item(doi=doi)]),want)
for key in ['DOI','title','type','URL']:
 v=item();v.pop(key);test('missing required',doc([v]),None)
v=item();v.pop('author');v.pop('issued');p=test('missing optional',doc([v]));assert p['records'][0]['authors']is None and p['records'][0]['issued_date_parts']is None;checks+=1
v=item();v.update(title=[],author=[],issued={'date-parts':[]});p=test('explicit empty',doc([v]),False);assert p['records'][0]['titles']==p['records'][0]['authors']==p['records'][0]['issued_date_parts']==[];checks+=1
v=item();v['title']=['No topic',' Voynich é𐐀 '];v['abstract']='OWNED NEVER PROJECT';v['author'][0]['affiliation']=[{'name':'OWNED NEVER PROJECT'}];p=test('all titles/raw Unicode/unknown fields',doc([v]));assert p['records'][0]['titles']==v['title']and'NEVER PROJECT'not in json.dumps(p);checks+=1
for key,value in [('title','Voynich'),('title',[True]),('title',['x']*5),('title',['x'*4097]),('author',True),('author',[{}]*51),('author',[{'given':None}]),('issued',[]),('issued',{'date-parts':[[True]]}),('issued',{'date-parts':[[10**12+1]]}),('DOI',None),('URL','x'*2049),('type',True)]:
 v=item();v[key]=value;test('field refusal',doc([v]),bad=True)
test('21rows',doc([item()]*21),bad=True);test('twenty rows',doc([item()]*20));v=item();v.pop('title');test('positive plus unknown',doc([v,item()]),True);test('negative plus unknown',doc([v,item('other')]),None)
for raw in [b'{"status":"ok","status":"ok"}',b'\xff',b'{"a":NaN}',b'{"a":1e999}',b'{"a":"\\ud800"}',b'[]',b'{}',b'{"status":"error"}']:test('strict/refused document',None,bad=True,raw=raw)
# Whole projection exact bound, no title/author/row shortening.
v=doc([item('Voynich '+'x'*2800,doi='10.1234/'+str(i))for i in range(8)]);base=A(json.dumps(v).encode(),s);size=lambda x:len(json.dumps(x,ensure_ascii=True,sort_keys=True,separators=(',',':')).encode());need=s['projection_cap']-size(base);assert need>0
for row in v['message']['items']:
 add=min(4096-len(row['title'][0]),need);row['title'][0]+='x'*add;need-=add
assert need==0;p=test('exact projection bound',v);assert size(p)==s['projection_cap'];checks+=1
for row in v['message']['items']:
 if len(row['title'][0])<4096:row['title'][0]+='x';break
test('over projection bound',v,bad=True)
data=json.dumps(doc([item()]),separators=(',',':')).encode();padded=data[:-1]+b' '*(s['body_cap']-len(data))+data[-1:];test('exact body bound',None,raw=padded);test('over body bound',None,bad=True,raw=padded+b' ')
def flow(index,bad=False,fault=None):
 folder=root+'/flow_'+str(index);io.local(folder).mkdir();source=folder+'/source.json';raw=b'{}'if bad else json.dumps(doc([item()]),separators=(',',':')).encode();io.local(source).open('xb').write(raw);c=dict(source=source,source_bytes=len(raw),source_SHA256=io.sha(source))
 if fault:r,f=fault.split(':');c['faults']={r:f}
 path=folder+'/config.json';io.write(path,c);return run(path,folder+'/run',True)
for i,fault in enumerate([None]+[r+':'+f for r in ['A','B']for f in ['failure','missing','deadline','disagreement','ledger_missing','ledger_mutation','ledger_truncation','input_mutation']]):
 a=flow(i,fault=fault);assert a['all_owned_children_ended']
 if fault is None:assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['primary']is True and a['projection']['item_count']==1
 elif fault.endswith(':disagreement'):assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['status']=='WITNESS_DISAGREEMENT'and a['primary']is None and a['projection']is None and a['complete_ledgers_identical']is False
 else:assert a['P0']!='PASS_SCOPED_PROVENANCE'
 checks+=1
a=flow('refused',True);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['projection']is None and a['primary']is None;checks+=1
raw=b'OWNED WHOLE ASCII\n'
for v,want in [(dict(exit_code=0,output=raw.decode()),True),(dict(exit_code=1,output=raw.decode()),False),(dict(exit_code=0,output=raw.decode()[:-1]),False),(dict(exit_code=0,output=raw.decode(),session_id=1),False)]:
 try:got=io.exact_return(v,raw)
 except Exception:got=False
 assert got is want;checks+=1
assert len(io.render(dict(P0='OWNED',status='OWNED',primary=p['primary'],complete_ledgers_identical=True,projection=p)))<=32768;checks+=1
paths=[p.relative_to(R).as_posix()for p in(R/'tools').glob('*E1063*')if p.is_file()and p.suffix=='.py'];paths+=['tools/E1057_transport.py','tools/E1000_frame_A.py','tools/E1000_frame_B.py','tools/E1010_process_tree_v2.py','data/metadata/E1063_input_spec.json'];io.write('data/metadata/E1063_qualification.json',dict(utc=io.now(),status='PASS',checks=checks,actual_source_requests=0,bindings={p:io.sha(p)for p in sorted(paths)}));print('E1063 owned transport/complete whitelist/missingness/limits/URI/process/receipt qualification PASS; no request.')
