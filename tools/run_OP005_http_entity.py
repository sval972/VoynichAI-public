from pathlib import Path
from io import BytesIO
from http.client import HTTPResponse
import gzip,json,sys,time,unittest,hashlib,platform
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.http_entity_retention import retain_http_entity
from src.corpus.retained_transfer import retain_stream

class Socket:
    def __init__(self,data):self.data=data
    def makefile(self,mode):return BytesIO(self.data)
def response(body,kind,length):
    header=b'HTTP/1.1 200 OK\r\n'+(b'Transfer-Encoding: chunked\r\n' if kind=='chunked' else ('Content-Length: '+str(length)+'\r\n').encode())+b'Content-Type: application/octet-stream\r\n\r\n'
    r=HTTPResponse(Socket(header+body));r.begin();return r,header
def chunk_body(payload,packing):
    wire=b'';intervals=[]
    for i in range(0,len(payload),packing):
        part=payload[i:i+packing];wire+=(hex(len(part))[2:]+'\r\n').encode();intervals.append([len(wire),len(wire)+len(part)])
        wire+=part+b'\r\n'
    return wire+b'0\r\n\r\n',intervals

def main():
    start=time.perf_counter();p=load('data/metadata/OP005_preregistration.json');assert platform.python_version()==p['python']
    verify_bindings(p['bindings']);verify_bindings(load('data/metadata/OP005_code_freeze.json')['bindings'])
    suite=unittest.defaultTestLoader.discover('tests',pattern='test_http_entity_retention.py')
    tests=unittest.TextTestRunner(verbosity=1).run(suite);assert tests.wasSuccessful()
    out=Path('results/OP005/v1');assert not out.exists();out.mkdir(parents=True)
    cache=Path('cache/OP005_grid');cache.mkdir(parents=True,exist_ok=True);target=cache/'current.bin';graph=Path(str(target.resolve())+'.errors.json')
    assert not target.exists() and not graph.exists();cases=[]
    for length in range(17):
        payload=bytes((37*i+11)%256 for i in range(length))
        for packing in (1,3,7):
            wire,intervals=chunk_body(payload,packing)
            for cut in range(len(wire)+1):
                for chunk in p['read_chunks']:cases.append(('chunked',length,packing,wire,intervals,cut,chunk))
    for length in range(33):
        wire=bytes((37*i+11)%256 for i in range(length))
        for cut in range(length+1):
            for chunk in p['read_chunks']:cases.append(('length',length,None,wire,[[0,length]],cut,chunk))
    assert len(cases)==9380;counts={};accepted_truncated_wire=0
    with (out/'questions.jsonl.gz').open('wb') as raw:
        with gzip.GzipFile(fileobj=raw,mode='wb',mtime=0) as zipped:
            for i,(kind,length,packing,wire,intervals,cut,chunk) in enumerate(cases):
                r,header=response(wire[:cut],kind,length)
                receipt=retain_http_entity(r,target,byte_cap=64,expected_length=None if kind=='chunked' else length,chunk_size=chunk)
                actual=target.read_bytes();graphs=load(graph)
                expected=b''.join(wire[a:min(b,cut)] for a,b in intervals if cut>a)
                assert actual==expected and receipt['retained_bytes']==len(actual)
                if len(expected)<length:assert not receipt['complete']
                if cut==len(wire):assert receipt['complete']
                if cut<len(wire) and receipt['complete']:accepted_truncated_wire+=1
                record=dict(case=i,kind=kind,length=length,packing=packing,wire_hex=wire.hex(),header_hex=header.hex(),
                    payload_intervals=intervals,cut=cut,chunk=chunk,retained_hex=actual.hex(),receipt=receipt,error_graph=graphs)
                zipped.write((json.dumps(record,separators=(',',':'))+'\n').encode());zipped.flush()
                for path in (target,graph):assert path.resolve().is_relative_to(Path.cwd().resolve());path.unlink()
                r.close();counts[kind]=counts.get(kind,0)+1
                assert time.perf_counter()-start < p['phase_seconds']
    assert counts==dict(chunked=7136,length=2244)
    examples=[]
    for kind,wire in [('read_lost_inner_payload',b'3\r\nab'),('unnormalized_read1_added_framing',b'3\r\nabc\r')]:
        old,_=response(wire,'chunked',0)
        if kind.startswith('unnormalized'):
            class Reader:
                def read(self,n):return old.read1(n)
            old_reader=Reader()
        else:old_reader=old
        baseline=retain_stream(old_reader,target,64,64,None);baseline_bytes=target.read_bytes();target.unlink();old.close()
        fresh,_=response(wire,'chunked',0);fixed=retain_http_entity(fresh,target,byte_cap=64,expected_length=None)
        fixed_bytes=target.read_bytes();error_graph=load(graph)
        examples.append(dict(kind=kind,wire_hex=wire.hex(),old_receipt=baseline,old_retained_hex=baseline_bytes.hex(),
                             new_receipt=fixed,new_retained_hex=fixed_bytes.hex(),error_graph=error_graph))
        for path in (target,graph):path.unlink()
        fresh.close()
    assert examples[0]['old_retained_hex']=='' and examples[0]['new_retained_hex']==b'ab'.hex()
    assert examples[1]['old_retained_hex']==b'abc\r'.hex() and examples[1]['new_retained_hex']==b'abc'.hex()
    dump(out/'fixed_counterexamples.json',examples)
    dump(out/'run_receipt.json',dict(all_complete=True,fixtures=tests.testsRun,questions=len(cases),counts=counts,
        client_accepted_incomplete_wire_after_payload=accepted_truncated_wire,no_network=True,
        bytes_exact=True,strict_wire_completeness_claimed=False,seconds=time.perf_counter()-start))
    assert sum(f.stat().st_size for f in out.rglob('*') if f.is_file())<p['output_byte_cap']
    print(load(out/'run_receipt.json'))

if __name__=='__main__':main()
