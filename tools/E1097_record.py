"""Invented response and full record; no closed actual trial records imported."""
import io as bytesio,http.client,hashlib,socket,urllib.request,unittest.mock as mock
from tools import E1097_io as io
from tools import E1096_transport as tr
from tools.E1096_projection_A import inspect as A
from tools.E1096_projection_B import inspect as B
from tools.E1097_json_contract import headers,encode,decode,persist
from tools.E1097_validator_A import check as checkA
from tools.E1097_validator_B import check as checkB
from tools.E1097_oracle import expected
class Sock:
    def __init__(self,raw):self.f=bytesio.BytesIO(raw)
    def makefile(self,*a,**k):return self.f
class Opener:
    def __init__(self,response):self.response=response;self.calls=0
    def open(self,req,timeout):
        self.calls+=1;assert req.get_method()=='GET' and req.full_url=='https://owned.invalid/fixture.html';return self.response

def run(mode):
    assert mode in ['OWNED','MEASURED'];root=io.BASE+'/'+mode;io.local(root).mkdir(parents=True,exist_ok=False);fixture=io.read('data/metadata/E1097_fixture.json');raw=io.local(fixture['path']).read_bytes();assert len(raw)==fixture['bytes'] and hashlib.sha256(raw).hexdigest()==fixture['SHA256'];s=io.read('data/metadata/E1096_callback_spec.json');attempts=[]
    def blocked(*a,**k):attempts.append('UNEXPECTED_NETWORK');raise RuntimeError('Owned network tripwire')
    wire=b'HTTP/1.1 200 OK\r\nContent-Type: text/html; charset=GB2312\r\nContent-Length: '+str(len(raw)).encode('ascii')+b'\r\nX-Owned: first\r\nX-Owned: second\r\n\r\n'+raw
    with mock.patch.object(socket,'create_connection',blocked),mock.patch.object(urllib.request.OpenerDirector,'open',blocked):
        response=http.client.HTTPResponse(Sock(wire));response.begin();response.url=s['url'];opener=Opener(response)
        retention=tr.acquire(s,io.local(root+'/retained_entity.bin'),opener=opener,clock=lambda:0);a=A(raw,s);b=B(raw,s)
    assert not attempts and opener.calls==1 and response.isclosed() and io.sha(root+'/retained_entity.bin')==fixture['SHA256']
    import json
    before=retention['header_pairs'];assert all(type(v) is tuple for v in before)
    roundtrip=json.loads(json.dumps(retention,allow_nan=False));tuple_inequality=roundtrip!=retention
    assert tuple_inequality and all(type(v) is list for v in roundtrip['header_pairs'])
    # Convert precisely the declared header-pair boundary; nothing else is coerced.
    retention['header_pairs']=headers(before)
    record=dict(schema=1,kind='OWNED_COMPLETE_HTTP_HTML_RECORD',source_GETs=0,network_attempts=len(attempts),retention=retention,projection_A=a,projection_B=b,uncertainty=dict(source_identity=None,nonASCII_meaning='UNASSESSED',independent_physical_truth=False,owned_unit_fixture=True,integer_count=1,finite_float=1.5))
    oracle=expected(mode);assert checkA(record,oracle) and checkB(record,oracle)
    stored=persist(io.local(root+'/record.json'),record);assert checkA(stored,record) and checkB(stored,record) and encode(stored)==encode(record)
    proof=dict(tuple_array_inequality_reproduced_on_invented_response=tuple_inequality,complete_persistence_with_explicit_boundary=True,whole_hand_oracle_match=True,record=root+'/record.json',record_SHA256=io.sha(root+'/record.json'),record_bytes=io.local(root+'/record.json').stat().st_size,real_source_GETs=0,real_network_attempts=len(attempts),no_original_cause_or_regrade_claim=True)
    return proof
