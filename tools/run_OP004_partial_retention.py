from pathlib import Path
from http.client import IncompleteRead
from io import BytesIO
from hashlib import sha256
import gzip,json,sys,time,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.retained_transfer import retain_stream

class Interrupted:
    def __init__(self,payload,cut):self.payload=payload;self.cut=cut;self.position=0
    def read(self,n):
        if self.position+n>self.cut or self.position>=self.cut:
            partial=self.payload[self.position:self.cut];self.position=self.cut
            raise IncompleteRead(partial,n-len(partial))
        value=self.payload[self.position:self.position+n];self.position+=len(value);return value

def main():
    start=time.perf_counter();p=load('data/metadata/OP004_preregistration.json')
    verify_bindings(p['bindings']);verify_bindings(load('data/metadata/OP004_code_freeze.json')['bindings'])
    suite=unittest.defaultTestLoader.discover('tests',pattern='test_retained_transfer.py')
    tests=unittest.TextTestRunner(verbosity=1).run(suite);assert tests.wasSuccessful()
    out=Path('results/OP004/v1');assert not out.exists();out.mkdir(parents=True)
    cache=Path('cache/OP004_grid');cache.mkdir(parents=True,exist_ok=True);target=cache/'current.bin';assert not target.exists()
    cases=[]
    for length in range(33):
        for cut in range(length+1):
            for chunk in (1,2,3,7,64):cases.append(('interrupted',length,cut,64,chunk))
        for chunk in (1,2,3,7,64):cases.append(('eof',length,None,64,chunk))
    for length in range(17):
        for cap in range(1,18):
            for chunk in (1,3,8):cases.append(('cap',length,None,cap,chunk))
    assert len(cases)==3837;counts={}
    with (out/'questions.jsonl.gz').open('wb') as raw:
        with gzip.GzipFile(fileobj=raw,mode='wb',mtime=0) as zipped:
            for i,(kind,length,cut,cap,chunk) in enumerate(cases):
                payload=bytes((37*k+11)%256 for k in range(length))
                stream=Interrupted(payload,cut) if kind=='interrupted' else BytesIO(payload)
                receipt=retain_stream(stream,target,cap,chunk,length);actual=target.read_bytes()
                expected=payload[:cut] if kind=='interrupted' else payload[:cap]
                assert actual==expected and receipt['sha256']==sha256(actual).hexdigest() and receipt['retained_bytes']==len(actual)
                if kind=='interrupted':assert not receipt['complete'] and receipt['termination']=='incomplete_read'
                else:assert receipt['complete']==(length<cap)
                row=dict(case=i,kind=kind,length=length,cut=cut,cap=cap,chunk=chunk,payload_hex=payload.hex(),retained_hex=actual.hex(),receipt=receipt)
                zipped.write((json.dumps(row,separators=(',',':'))+'\n').encode());zipped.flush()
                assert target.resolve().is_relative_to(Path.cwd().resolve());target.unlink()
                counts[kind]=counts.get(kind,0)+1
                assert time.perf_counter()-start < p['phase_seconds']
    assert counts==dict(interrupted=2805,eof=165,cap=867)
    dump(out/'run_receipt.json',dict(all_complete=True,fixtures=tests.testsRun,grid_questions=len(cases),counts=counts,
        bytes_compared_exactly=True,no_network=True,seconds=time.perf_counter()-start))
    print(load(out/'run_receipt.json'))

if __name__=='__main__':main()
