"""Owned fixtures only: metadata, real installed HTTPResponse, process and receipt checks."""
from pathlib import Path
import sys,json,copy,io as bytesio,http.client,urllib.error,unittest.mock as mock
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1079_io as io
from tools.E1079_projection_A import inspect as A
from tools.E1079_projection_B import inspect as B
from tools.E1079_driver import run
from tools import E1079_transport as tr
root=io.BASE+'/qualification';io.local(root).mkdir(parents=True,exist_ok=False);s=io.read(io.SPEC);checks=0;fixture_count=0
def check(want):
    global checks
    assert want;checks+=1
def manifest(v=3,n=2,label='Add MS 10037'):
    obj={'@context':'http://iiif.io/api/presentation/'+str(v)+'/context.json',('@type'if v==2 else'type'):('sc:Manifest'if v==2 else'Manifest'),('@id'if v==2 else'id'):s['url'],'label':label}
    pages=[{('@type'if v==2 else'type'):('sc:Canvas'if v==2 else'Canvas'),('@id'if v==2 else'id'):'https://owned.invalid/canvas/'+str(i),'label':str(i),'width':100,'height':200}for i in range(n)]
    if v==2:obj['sequences']=[{'canvases':pages}]
    else:obj['items']=pages
    return obj
def raw(obj):return json.dumps(obj,ensure_ascii=True,separators=(',',':')).encode('ascii')
def test(obj,bad=False,primary=True):
    global fixture_count
    data=obj if type(obj)is bytes else raw(obj);values=[]
    for func in [A,B]:
        try:v=func(data,s)
        except Exception:v='REFUSED'
        values.append(v)
    check(values[0]==values[1]);check((values[0]=='REFUSED')==bad)
    if not bad:
        p=values[0];check(p['primary']is primary);check(p['summary']['canvas_count']==len(p['canvases']));check([x['index']for x in p['canvases']]==list(range(len(p['canvases']))))
    path=root+'/fixture_'+str(fixture_count)+'.bin';fixture_count+=1;io.local(path).open('xb').write(data)
    return values[0]
for v in [2,3]:
    test(manifest(v));test(manifest(v,1));test(manifest(v,512));test(manifest(v,0),True);test(manifest(v,513),True)
    for lab,expected in [('ADDms10037',True),('Add\tMS\r\n10037',True),('xAdd MS 10037',False),('Add MS 100370',False),('Add MS 10037x',False),('ΩAdd MS 10037',True),('',False),('London: Add MS 10037; ADD MS10037',True)]:test(manifest(v,label=lab),primary=expected)
    labels=[{'en':['Add MS 10037'],'la':['Alias']} ,{}, {'en':[]}]if v==3 else[{'@value':'Add MS 10037','@language':'en'},[{'@value':'Alias'},{'@value':'Add MS 10037'}],[]]
    for lab in labels:test(manifest(v,label=lab),primary=lab not in [{},{'en':[]},[]])
    wrong=manifest(v);wrong['@id'if v==2 else'id']=s['url']+'MISMATCH';test(wrong,primary=False);del wrong['label'];test(wrong,primary=False)
    obj=manifest(v);del obj['label'];p=test(obj,primary=None);check(p['summary']['raw_root_label']is None and not p['summary']['root_label_present'])
    for lab in [None,True,3,{'en':'bad'}if v==3 else{'@language':'en'},'x'*2047]:test(manifest(v,label=lab),True)
    for dim in [0,-1,True,1.0,None,1000001,'2']:
        obj=manifest(v);pages=obj['items']if v==3 else obj['sequences'][0]['canvases'];pages[0]['width']=dim;test(obj,True)
    obj=manifest(v);pages=obj['items']if v==3 else obj['sequences'][0]['canvases'];del pages[0]['width'];p=test(obj);check(p['canvases'][0]['width']is None and not p['summary']['dimensions_complete'])
    for key,val in [(('@id'if v==2 else'id'),''),(('@id'if v==2 else'id'),'Ω'),(('@id'if v==2 else'id'),'a'*2049),(('@type'if v==2 else'type'),'wrong')]:
        obj=manifest(v);pages=obj['items']if v==3 else obj['sequences'][0]['canvases'];pages[1][key]=val;test(obj,True)
    obj=manifest(v);pages=obj['items']if v==3 else obj['sequences'][0]['canvases'];pages[1]['@id'if v==2 else'id']=pages[0]['@id'if v==2 else'id'];test(obj,True)
    obj=manifest(v);pages=obj['items']if v==3 else obj['sequences'][0]['canvases'];pages.reverse();p=test(obj);check(p['canvases'][0]['id'].endswith('/1'))
    obj=manifest(v);obj['rights']=None;obj['items_ignored']={'service':'https://owned.invalid/NEVER_ACCESS'};p=test(obj);check(p['summary']['rights_field_presence']['rights'])
for ctx in [None,[],['http://iiif.io/api/presentation/2/context.json','http://iiif.io/api/presentation/3/context.json'],['http://iiif.io/api/presentation/3/context.json']*9,'http://iiif.io/api/presentation/4/context.json',{'x':'y'},'x'*1025]:
    obj=manifest();obj['@context']=ctx;test(obj,True)
for scheme in ['http','https']:
    obj=manifest();obj['@context']=scheme+'://iiif.io/api/presentation/3/context.json';test(obj)
obj=manifest(2);obj['sequences']*=2;test(obj,True)
for data in [b'{}',b'[]',b'\xff',b'\xef\xbb\xbf'+raw(manifest()),raw(manifest())+b'X',b'{"x":1,"x":2}',raw(manifest()).replace(b'"width":100',b'"width":NaN'),raw(manifest()).replace(b'"width":100',b'"width":1e999'),raw(manifest()).replace(b'Add MS 10037',b'\\ud800')]:test(data,True)
base=manifest();base['owned_padding']='';data=raw(base);base['owned_padding']='x'*(s['body_cap']-len(data));exact=raw(base);check(len(exact)==s['body_cap']);test(exact);test(exact+b'X',True)
# Headers and qualified installed HTTPResponse.read1, no real sockets/network.
class Sock:
    def __init__(self,data):self.file=bytesio.BytesIO(data)
    def makefile(self,*args,**kwargs):return self.file
def response(body=b'{}',headers=b'Content-Type: application/json\r\n',status=b'200 OK'):
    r=http.client.HTTPResponse(Sock(b'HTTP/1.1 '+status+b'\r\n'+headers+b'\r\n'+body));r.begin();r.url=s['url'];return r
class Open:
    def __init__(self,r):self.r=r;self.calls=0
    def open(self,req,timeout):
        self.calls+=1;check(req.get_method()=='GET'and timeout==s['socket_seconds']);check(req.full_url==s['url']);return self.r
transfer_count=0
def transfer(r,spec=s,clock=lambda:0):
    global transfer_count
    p=root+'/transfer_'+str(transfer_count)+'.bin';transfer_count+=1;op=Open(r);m=tr.acquire(spec,io.local(p),op,clock);check(op.calls==1)
    if m['entity']is None:check(not io.local(p).exists()and m['explicit_read_calls']==0)
    else:check(io.sha(p)==m['entity']['sha256'])
    return m,p
for mime in [b'application/json',b'application/ld+json; charset="utf-8"',b'APPLICATION/JSON;CHARSET=utf8']:
    m,p=transfer(response(headers=b'Content-Type: '+mime+b'\r\nContent-Length: 2\r\n'));check(m['body_status']=='COMPLETE'and io.local(p).read_bytes()==b'{}')
bad_headers=[b'',b'Content-Type: text/html\r\n',b'Content-Type: application/json; charset=latin1\r\n',b'Content-Type: application/json; charset=utf8; charset=utf8\r\n',b'Content-Type: application/json\r\nContent-Type: application/json\r\n',b'Content-Type: application/json\r\nContent-Encoding: gzip\r\n',b'Content-Type: application/json\r\nContent-Length: 2\r\nContent-Length: 2\r\n',b'Content-Type: application/json\r\nContent-Length: -1\r\n',b'Content-Type: application/json\r\nContent-Length: 4194305\r\n',b'Content-Type: application/json\r\nTransfer-Encoding: gzip\r\n',b'Content-Type: application/json\r\nTransfer-Encoding: chunked\r\nContent-Length: 2\r\n',b'Content-Type: application/json\r\nTransfer-Encoding: chunked\r\nTransfer-Encoding: chunked\r\n',b'Content-Type: application/json\r\nContent-Encoding: identity\r\nContent-Encoding: identity\r\n']
for h in bad_headers:
    r=response(headers=h);r.read1=lambda n:(_ for _ in ()).throw(AssertionError('Header refusal read body'));m,p=transfer(r);check(m['body_status']=='HEADER_OR_STATUS_REFUSAL')
for status in [b'302 Found',b'503 Failed']:
    m,p=transfer(response(status=status));check(m['body_status']=='HEADER_OR_STATUS_REFUSAL')
r=response();r.url+='?changed';m,p=transfer(r);check(m['body_status']=='HEADER_OR_STATUS_REFUSAL')
small=dict(s,body_cap=8,chunk_size=3)
for data,status in [(b'12345678','COMPLETE'),(b'123456789','OVER_CAP'),(b'12','COMPLETE')]:
    m,p=transfer(response(data),small);check(m['body_status']==status and io.local(p).read_bytes()==data)
m,p=transfer(response(b'12',b'Content-Type: application/json\r\nContent-Length: 5\r\n'),small);check(m['body_status']=='RETAINED_NOT_ADMITTED')
m,p=transfer(response(b'2\r\n{}\r\n0\r\n\r\n',b'Content-Type: application/json\r\nTransfer-Encoding: chunked\r\n'),small);check(m['body_status']=='COMPLETE'and io.local(p).read_bytes()==b'{}')
m,p=transfer(response(b'2\r\n{}\r\n4\r\nX',b'Content-Type: application/json\r\nTransfer-Encoding: chunked\r\n'),small);check(m['body_status']=='RETAINED_NOT_ADMITTED'and io.local(p).read_bytes()==b'{}X'and m['entity']['error_graphs'])
# Late data/EOF are retained but never admitted; next read refused without data loss.
for values in [[0,0,21,21,21],[0,0,0,0,21,21]]:
    ticks=iter(values);clock=lambda:next(ticks,21);m,p=transfer(response(b'AB'),small,clock);check(m['body_status']=='DEADLINE'and io.local(p).read_bytes()==b'AB')
class Unknown:
    code=200;headers={'Content-Type':'application/json'}
    def geturl(self):return s['url']
    def close(self):pass
m,p=transfer(Unknown());check(m['body_status']=='UNQUALIFIED_READER_REFUSAL')
error=urllib.error.URLError(OSError(123,'owned failure'));graph=tr.pre_http_graph(error);check(len(graph['nodes'])==2 and graph['nodes'][1]['errno']==123)
class BrokenOpen:
    def open(self,*a,**k):raise error
m=tr.acquire(s,io.local(root+'/absent.bin'),BrokenOpen());check(m['body_status']=='TRANSPORT_ERROR'and not io.local(root+'/absent.bin').exists())
# Disk failure/short-write must escape retention rather than become successful acquisition.
original_open=Path.open
class ShortWriter:
    def __enter__(self):return self
    def __exit__(self,*a):pass
    def write(self,b):return len(b)-1
    def flush(self):pass
def short_open(path,*a,**kw):
    if path.name=='shortwrite.bin':return ShortWriter()
    return original_open(path,*a,**kw)
with mock.patch.object(Path,'open',short_open):
    try:tr.retain_response(response(b'AB'),io.local(root+'/shortwrite.bin'),small,None,lambda:0);raised=False
    except OSError:raised=True
    check(raised)
with mock.patch.object(Path,'open',side_effect=OSError('Owned disk failure')):
    try:tr.retain_response(response(),io.local(root+'/diskfail.bin'),small,None,lambda:0);raised=False
    except OSError:raised=True
    check(raised)
for i,fault in enumerate([None]+[r+':'+f for r in ['A','B']for f in ['failure','missing','deadline','disagreement','ledger_missing','ledger_mutation','ledger_truncation','input_mutation']]):
    folder=root+'/flow_'+str(i);io.local(folder).mkdir();source=folder+'/manifest.bin';io.local(source).open('xb').write(raw(manifest()));c=dict(source=source,source_bytes=io.local(source).stat().st_size,source_SHA256=io.sha(source))
    if fault:r,f=fault.split(':');c['faults']={r:f}
    path=folder+'/config.json';io.write(path,c);audit=run(path,folder+'/run',True);check(audit['all_owned_children_ended'])
    if fault is None:check(audit['P0']=='PASS_SCOPED_PROVENANCE'and audit['primary']is True)
    elif fault.endswith(':disagreement'):check(audit['P0']=='PASS_SCOPED_PROVENANCE'and audit['status']=='WITNESS_DISAGREEMENT'and audit['primary']is None)
    else:check(audit['P0']!='PASS_SCOPED_PROVENANCE')
whole=b'OWNED WHOLE ASCII\n'
for value,want in [(dict(exit_code=0,output=whole.decode()),True),(dict(exit_code=True,output=whole.decode()),False),(dict(exit_code=1,output=whole.decode()),False),(dict(exit_code=0,output=whole.decode()[:-1]),False),(dict(exit_code=0,output=whole.decode(),session_id=3),False)]:
    try:got=io.exact_return(value,whole)
    except Exception:got=False
    check(got is want)
check(len(io.render(dict(P0='OWNED',status='OWNED',primary=True,complete_ledgers_identical=True,projection=A(raw(manifest()),s))))<=s['view_cap'])
from tools.E1079_parameter_origin import qualify_and_record
checks+=qualify_and_record()
paths=[p.relative_to(R).as_posix()for p in(R/'tools').glob('*E1079*')if p.is_file()and p.suffix=='.py'];paths+=['tools/E1010_process_tree_v2.py',io.SPEC,'src/corpus/http_entity_retention.py','src/corpus/retained_transfer.py']
io.write('data/metadata/E1079_qualification.json',dict(utc=io.now(),status='PASS',checks=checks,fixtures=fixture_count,actual_source_requests=0,bindings={p:io.sha(p)for p in sorted(paths)}));print('E1079 owned metadata/stream/header/deadline/error/disk/process/receipt qualification PASS; actual source untouched.')
