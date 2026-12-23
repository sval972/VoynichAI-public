from pathlib import Path
import sys,json,copy,io as bytesio,http.client,unittest.mock as mock
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1085_io as io
from tools import E1085_transport as tr
root=io.BASE+'/qualification/transport_v1';io.local(root).mkdir(parents=True,exist_ok=False);s=io.read(io.SPEC);checks=0
def check(v):
 global checks
 assert v;checks+=1
class Sock:
    def __init__(self,data):self.f=bytesio.BytesIO(data)
    def makefile(self,*a,**k):return self.f
def response(data=b'AB',headers=b'Content-Type: application/pdf\r\n',status=b'200 OK'):
    r=http.client.HTTPResponse(Sock(b'HTTP/1.1 '+status+b'\r\n'+headers+b'\r\n'+data));r.begin();r.url=s['url'];return r
class Opener:
    def __init__(self,r):self.r=r;self.calls=0
    def open(self,req,timeout):self.calls+=1;check(req.full_url==s['url']and req.get_method()=='GET'and timeout==s['socket_seconds']);return self.r
n=0
def transfer(r,spec=s,clock=lambda:0):
    global n
    p=root+'/transfer_'+str(n)+'.bin';n+=1;op=Opener(r);m=tr.acquire(spec,io.local(p),op,clock);check(op.calls==1)
    if m['entity']is None:check(m['explicit_read_calls']==0 and not io.local(p).exists())
    else:check(io.sha(p)==m['entity']['sha256'])
    return m,p
for headers in [b'',b'Content-Type: application/json\r\n',b'Content-Type: application/pdf; charset=utf-8\r\n',b'Content-Type: application/pdf\r\nContent-Type: application/pdf\r\n',b'Content-Type: application/pdf\r\nContent-Encoding: gzip\r\n',b'Content-Type: application/pdf\r\nContent-Length: 8388609\r\n',b'Content-Type: application/pdf\r\nTransfer-Encoding: chunked\r\nContent-Length: 2\r\n']:
    r=response(headers=headers);r.read1=lambda n:(_ for _ in ()).throw(AssertionError('Refused header read body'));m,p=transfer(r);check(m['body_status']=='HEADER_OR_STATUS_REFUSAL')
small=dict(s,body_cap=8,chunk_size=3)
for data,status in [(b'12345678','COMPLETE'),(b'123456789','OVER_CAP')]:m,p=transfer(response(data),small);check(m['body_status']==status and io.local(p).read_bytes()==data)
m,p=transfer(response(b'AB',b'Content-Type: application/pdf\r\nContent-Length: 5\r\n'),small);check(m['body_status']=='RETAINED_NOT_ADMITTED')
m,p=transfer(response(b'2\r\nAB\r\n4\r\nX',b'Content-Type: application/pdf\r\nTransfer-Encoding: chunked\r\n'),small);check(m['body_status']=='RETAINED_NOT_ADMITTED'and io.local(p).read_bytes()==b'ABX'and m['entity']['error_graphs'])
ticks=iter([0,0,21,21,21]);m,p=transfer(response(b'AB'),small,lambda:next(ticks,21));check(m['body_status']=='DEADLINE'and io.local(p).read_bytes()==b'AB')
with mock.patch.object(Path,'open',side_effect=OSError('Owned preservation failure')):
    try:tr.retain_response(response(),io.local(root+'/absent_diskfail.bin'),small,None,lambda:0);raised=False
    except OSError:raised=True
    check(raised)
whole=b'OWNED WHOLE ASCII\n'
for v,want in [(dict(exit_code=0,output=whole.decode()),True),(dict(exit_code=True,output=whole.decode()),False),(dict(exit_code=1,output=whole.decode()),False),(dict(exit_code=0,output=whole.decode()[:-1]),False),(dict(exit_code=0,output=whole.decode(),session_id=3),False)]:
    try:got=io.exact_return(v,whole)
    except Exception:got=False
    check(got is want)

paths=['tools/qualify_E1085_transport_OP.py','tools/E1085_transport.py','tools/E1085_io.py','src/corpus/http_entity_retention.py','src/corpus/retained_transfer.py',io.SPEC]
io.write('data/metadata/E1085_transport_qualification_v1.json',dict(utc=io.now(),status='PASS',checks=checks,new_source_GETs=0,bindings={p:io.sha(p)for p in paths}));print('E1085 owned header/zero-read/stream/deadline/disk/whole-receipt qualification PASS; zero source GETs.')
