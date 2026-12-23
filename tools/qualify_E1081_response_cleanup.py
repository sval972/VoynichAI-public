"""Target actual acquire.finally closure after owned fixture finalizer warning; no source."""
from pathlib import Path
import sys,io as bytesio,http.client,unittest.mock as mock,gc
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1081_io as io
from tools import E1081_transport as tr
root=io.BASE+'/qualification/response_cleanup';io.local(root).mkdir(exist_ok=False);s=dict(io.read(io.SPEC),url=io.read(io.SPEC)['targets'][0]['url']);unraisable=[];old=sys.unraisablehook;sys.unraisablehook=lambda e:unraisable.append(type(e.exc_value).__name__)
class Sock:
    def __init__(self,data):self.f=bytesio.BytesIO(data)
    def makefile(self,*a,**k):return self.f
class Open:
    def __init__(self,r):self.r=r
    def open(self,*a,**k):return self.r
cases=[(b'Content-Type: image/jpeg\r\n',b'AB',False),(b'Content-Type: text/html\r\n',b'AB',False),(b'Content-Type: image/jpeg\r\nTransfer-Encoding: chunked\r\n',b'2\r\nAB\r\n4\r\nX',False),(b'Content-Type: image/jpeg\r\n',b'AB',True)]
try:
    for i,(headers,body,disk)in enumerate(cases):
        r=http.client.HTTPResponse(Sock(b'HTTP/1.1 200 OK\r\n'+headers+b'\r\n'+body));r.begin();r.url=s['url'];op=Open(r);path=io.local(root+'/'+str(i)+'.bin')
        if disk:
            with mock.patch.object(Path,'open',side_effect=OSError('Owned disk failure')):
                try:tr.acquire(s,path,op,lambda:0);raised=False
                except OSError:raised=True
            assert raised
        else:tr.acquire(s,path,op,lambda:0)
        assert r.fp is None and r.closed;del r,op;gc.collect()
    assert not unraisable
finally:sys.unraisablehook=old
io.write('data/metadata/E1081_response_cleanup_qualification.json',dict(utc=io.now(),status='PASS',actual_acquire_finally_paths_checked=len(cases),unraisable_exceptions=unraisable,original_fixture_warning_preserved=True,original_qualification_guard_SHA256=io.sha('logs/storage_resume_2026_10_03/OP_E1081_qualification_v1_guard.json'),original_qualification_log_SHA256=io.sha('logs/storage_resume_2026_10_03/OP_E1081_qualification_v1.log'),scope='Actual acquire closes response under success/header refusal/read error/preservation error; direct fixture temporary finalization not claimed clean',new_source_requests=0,bindings={p:io.sha(p)for p in ['tools/qualify_E1081_response_cleanup.py','tools/E1081_transport.py']}));print('E1081 actual acquire finally/response closure controls PASS; original owned warning retained.')
