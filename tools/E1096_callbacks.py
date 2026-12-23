"""Controlled callbacks only: HTTPResponse in memory, scoped connection tripwire."""
from pathlib import Path
import io as bytesio,http.client,socket,urllib.request,unittest.mock as mock,hashlib,sys
from tools import E1096_io as io
from tools import E1096_transport as tr
from tools.E1096_projection_A import inspect as A
from tools.E1096_projection_B import inspect as B
class Sock:
    def __init__(self,data):self.f=bytesio.BytesIO(data)
    def makefile(self,*args,**kwargs):return self.f
class Opener:
    def __init__(self,response):self.response=response;self.calls=0
    def open(self,req,timeout):
        self.calls+=1;assert req.get_method()=='GET' and req.full_url=='https://owned.invalid/fixture.html';return self.response
def run(role,folder):
    assert role in ['ORDINARY_HTML','REVIEWED_NETWORK_HTML'];s=io.read('data/metadata/E1096_callback_spec.json');f=io.read('data/metadata/E1096_owned_fixture.json');raw=io.local(f['path']).read_bytes();assert len(raw)==f['bytes'] and hashlib.sha256(raw).hexdigest()==f['SHA256']
    assert io.local(folder).is_relative_to(io.local(io.BASE));io.local(folder).mkdir(parents=True,exist_ok=False)
    attempts=[];controlled_open_calls=0;retention=None
    def blocked(*args,**kwargs):attempts.append('UNEXPECTED_NETWORK');raise RuntimeError('Owned no-network tripwire')
    with mock.patch.object(socket,'create_connection',blocked),mock.patch.object(urllib.request.OpenerDirector,'open',blocked):
        if role=='REVIEWED_NETWORK_HTML':
            wire=b'HTTP/1.1 200 OK\r\nContent-Type: text/html; charset=GB2312\r\nContent-Length: '+str(len(raw)).encode('ascii')+b'\r\n\r\n'+raw
            response=http.client.HTTPResponse(Sock(wire));response.begin();response.url=s['url'];opener=Opener(response)
            retention=tr.acquire(s,io.local(folder+'/retained_entity.bin'),opener=opener,clock=lambda:0);controlled_open_calls=opener.calls
            assert retention['body_status']=='COMPLETE' and retention['logical_open_calls']==1 and retention['entity']['retained_bytes']==len(raw) and io.local(folder+'/retained_entity.bin').read_bytes()==raw
        a=A(raw,s);b=B(raw,s);assert a==b==f['oracle']
    assert not attempts and io.sha(f['path'])==f['SHA256']
    pdf_modules=[n for n in sys.modules if n=='fitz' or n.startswith(('fitz.','pymupdf','pypdf'))];assert not pdf_modules
    result=dict(role=role,complete_ledgers_identical=True,full_hand_oracle_match=True,retained_fixture_SHA256=f['SHA256'],retained_fixture_bytes=len(raw),controlled_open_calls=controlled_open_calls,real_network_attempts=len(attempts),PDF_modules_loaded=pdf_modules,source_bytes=0,projection=a,retention=retention)
    io.write(folder+'/callback_result.json',result);return result
