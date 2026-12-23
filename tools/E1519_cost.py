"""One owned cost pass perphase, no actual manuscript/configuration reads."""
from collections import Counter
from fractions import Fraction as F
import ctypes,json,random,sys,time,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1480 as old
from tools import E1519_math as core
base=old.base


def working_set():
    class Counters(ctypes.Structure):
        _fields_=[('cb',ctypes.c_ulong),('PageFaultCount',ctypes.c_ulong),*[(x,ctypes.c_size_t) for x in ('PeakWorkingSetSize','WorkingSetSize','QuotaPeakPagedPoolUsage','QuotaPagedPoolUsage','QuotaPeakNonPagedPoolUsage','QuotaNonPagedPoolUsage','PagefileUsage','PeakPagefileUsage')]]
    out=Counters();out.cb=ctypes.sizeof(out);handle=ctypes.windll.kernel32.GetCurrentProcess;handle.restype=ctypes.c_void_p
    assert ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(handle()),ctypes.byref(out),out.cb)
    return out.WorkingSetSize


def fixture():
    rng=random.Random(1519000);alphabet=sorted(base.ALPHABET);common=Counter();classes=[Counter(),Counter()]
    def word():return ''.join(rng.choices(alphabet,weights=[1+(i%5) for i in range(len(alphabet))],k=rng.randrange(2,11)))
    for i in range(1000):
        w=word();n=1+i%4;common[w]+=n;classes[i%2][w]+=n
    tails=[[word() for _ in range(8)] for _ in range(50)]
    return alphabet,common,classes,tails


def main(audit):
    ph='auditor' if audit else 'producer';out=ROOT/f'results/E1519/{ph}_cost.json';assert not out.exists();progress=ROOT/f'logs/E1519/{ph}_cost_progress.jsonl';start=time.monotonic();peak=0
    try:
        alphabet,counts,classes,tails=fixture();parents=[core.ParentLaw(old.ProfileLaw(counts,c,alphabet,audit),audit) for c in classes];records=[]
        with progress.open('x',encoding='utf8') as f:
            for i,words in enumerate(tails):
                assert time.monotonic()-start<120,'OWNED_TIME_CAP';size=working_set();peak=max(size,peak);assert size<=1024**3,'OWNED_MEMORY_CAP'
                values=core.mixture_prefixes(words,parents,[core.log(.5)]*2);r=dict(index=i,prefixes=values);records.append(r);f.write(json.dumps(r,sort_keys=True)+'\n');f.flush()
        seconds=time.monotonic()-start;forecast=seconds*2257/50;assert seconds<=120,'OWNED_TIME_CAP'
        result=dict(phase=ph,seconds=seconds,forecast_native_score_seconds=forecast,cost_admitted=forecast<=300,peak_working_set_bytes=peak,alphabet_size=len(alphabet),invented_tails=50,words_per_tail=8,records=records,source_reads=0,root_cache_sizes=[len(p.words) for p in parents],input_fixture_sha256=old.sha256(old.encode([alphabet,counts,classes,tails])).hexdigest())
        if audit:
            other=json.loads((ROOT/'results/E1519/producer_cost.json').read_text());assert other['input_fixture_sha256']==result['input_fixture_sha256'];error=max(abs(a-b) for x,y in zip(other['records'],records,strict=True) for model in x['prefixes'] for a,b in zip(x['prefixes'][model],y['prefixes'][model],strict=True));assert error<=1e-8;result['maximum_replay_delta']=error
        assert len(json.dumps(result))<32*1024**2;out.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='records'}))
    except BaseException:
        failure=ROOT/f'logs/E1519/{ph}_cost_original_failure.txt';failure.write_text(traceback.format_exc());raise


if __name__=='__main__':main('--audit' in sys.argv)
