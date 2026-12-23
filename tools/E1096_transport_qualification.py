"""Invented complete HTTP/retention hand cases, zero network under a tripwire."""
import copy,http.client,urllib.request,socket,unittest.mock as mock
from tools import E1096_io as io
from tools import E1096_transport as tr
from tools.E1096_callbacks import Sock,Opener

def run(add,root):
    io.local(root).mkdir(exist_ok=False);s=io.read('data/metadata/E1096_callback_spec.json');rows=[];attempts=[]
    def blocked(*a,**k):attempts.append('NETWORK');raise RuntimeError('No network in owned controls')
    with mock.patch.object(socket,'create_connection',blocked),mock.patch.object(urllib.request.OpenerDirector,'open',blocked):
        for name,headers,want in [
            ('good',[('Content-Type','text/html'),('Content-Length','3')],True),
            ('no_type',[('Content-Length','3')],False),
            ('duplicate_type',[('Content-Type','text/html')]*2,False),
            ('duplicate_length',[('Content-Type','text/html'),('Content-Length','3'),('content-length','3')],False),
            ('negative_length',[('Content-Type','text/html'),('Content-Length','-1')],False),
            ('oversize_length',[('Content-Type','text/html'),('Content-Length','999999')],False),
            ('encoded',[('Content-Type','text/html'),('Content-Encoding','gzip')],False),
            ('length_and_chunk',[('Content-Type','text/html'),('Transfer-Encoding','chunked'),('Content-Length','3')],False),
            ('bad_mime',[('Content-Type','application/pdf')],False),
            ('extra_parameter',[('Content-Type','text/html; unknown=x')],False)]:
            passed,length=tr.headers_ok(headers,s);add(passed is want);rows.append(dict(name=name,header_admitted=passed,declared_length=length))
        cases=[
            ('complete',b'HTTP/1.1 200 OK\r\nContent-Type: text/html\r\nContent-Length: 3\r\n\r\nABC','COMPLETE',b'ABC'),
            ('short',b'HTTP/1.1 200 OK\r\nContent-Type: text/html\r\nContent-Length: 5\r\n\r\nABC','RETAINED_NOT_ADMITTED',b'ABC'),
            ('missing_type',b'HTTP/1.1 200 OK\r\nContent-Length: 3\r\n\r\nABC','HEADER_OR_STATUS_REFUSAL',None),
            ('status302',b'HTTP/1.1 302 Found\r\nContent-Type: text/html\r\nContent-Length: 3\r\nLocation: https://owned.invalid/else\r\n\r\nABC','HEADER_OR_STATUS_REFUSAL',None),
            ('chunked',b'HTTP/1.1 200 OK\r\nContent-Type: text/html\r\nTransfer-Encoding: chunked\r\n\r\n3\r\nABC\r\n0\r\n\r\n','COMPLETE',b'ABC'),
            ('bad_chunk',b'HTTP/1.1 200 OK\r\nContent-Type: text/html\r\nTransfer-Encoding: chunked\r\n\r\n3\r\nABC\r\nZ\r\n','RETAINED_NOT_ADMITTED',b'ABC'),
            ('over_cap',b'HTTP/1.1 200 OK\r\nContent-Type: text/html\r\n\r\nABCDE','OVER_CAP',b'ABCD'),
            ('late_chunk',b'HTTP/1.1 200 OK\r\nContent-Type: text/html\r\nContent-Length: 3\r\n\r\nABC','DEADLINE',b'ABC')]
        for name,wire,status,raw in cases:
            spec=copy.deepcopy(s)
            if name=='over_cap':spec['body_cap']=3
            response=http.client.HTTPResponse(Sock(wire));response.begin();response.url=s['url'];opener=Opener(response);path=root+'/'+name+'.bin'
            calls=[0]
            def clock():calls[0]+=1;return (0 if calls[0]<=2 else 10) if name=='late_chunk' else 0
            r=tr.acquire(spec,io.local(path),opener=opener,clock=clock)
            add(r['body_status']==status and opener.calls==1 and response.isclosed())
            add((not io.local(path).exists() and r['entity'] is None and r['explicit_read_calls']==0) if raw is None else io.local(path).read_bytes()==raw and r['entity']['retained_bytes']==len(raw))
            rows.append(dict(name=name,result=r,expected_raw_hex=None if raw is None else raw.hex()))
        add(not attempts)
    io.write(root+'/complete_ledger.json',dict(source_GETs=0,real_network_attempts=len(attempts),rows=rows))
