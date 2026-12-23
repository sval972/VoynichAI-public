"""Read retained invented outputs once; never rerun fits or source workers."""
from pathlib import Path
from hashlib import sha256
import gzip,json,sys,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1539 as science
from tools.E1519_cost import working_set
base= science.base
OUT='results/E1553/retained_verification';REG='data/metadata/E1553_retained_registration.json'

def main():
    reg=base.load(REG);assert all(base.sha(p)==h for p,h in reg['bindings'].items());assert not (ROOT/OUT/'started.json').exists();base.write(OUT+'/started.json',dict(source_payload_reads=0,new_fit_passes=0));start=time.monotonic();results=[];receipts=[];consumed=[]
    try:
        for p,h in reg['artifacts'].items():
            assert time.monotonic()-start<60 and working_set()<128*1024**2;consumed.append(p);raw=(ROOT/p).read_bytes();assert sha256(raw).hexdigest()==h
            if p.endswith('.gz'):raw=gzip.decompress(raw)
            assert len(raw)<8*1024**2;d=json.loads(raw)
            if p.endswith('.gz'):results.append(d)
            else:receipts.append(d)
        assert len(results)==len(receipts)==2 and all(r['seconds']<240 and r['peak_working_set_bytes']<512*1024**2 for r in receipts)
        maximum=science.compare(*results)
        for r in results:science.compare(r,json.loads(science.encode(r)))
        invented=dict(word_total_intervals=dict(A=(1891,1926)));normalized=json.loads(science.encode(invented));assert normalized==dict(word_total_intervals=dict(A=[1891,1926]));assert normalized==json.loads(science.encode(normalized))
        result=dict(status='PASS_RETAINED_ARTIFACT_VERIFICATION',original_qualifications_remain_failed=True,source_payload_reads=0,new_fit_passes=0,artifacts_consumed=consumed,maximum_audit_delta=maximum,fullsize_receipts=receipts,native_only_change='JSONcanonicalize before comparison, no numerical change',seconds=time.monotonic()-start);base.write(OUT+'/complete.json',result);print(json.dumps(result))
    except BaseException as e:base.write(OUT+'/original_failure.json',dict(error_type=type(e).__name__,error=str(e),artifacts_consumed=consumed,source_payload_reads=0,new_fit_passes=0));raise

if __name__=='__main__':main()
