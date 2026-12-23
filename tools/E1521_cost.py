"""One owned spacing cost pass perphase; synthetic strings and coefficients."""
from collections import Counter
from hashlib import sha256
from math import log
from pathlib import Path
from random import Random
import json,sys,time,traceback
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1480 as old
from tools import E1495_grammar as grammar
from tools import E1521_math as core
from tools.E1519_cost import working_set
from tools.E1520 import compare


def fixture():
    rng=Random(1521000);alphabet=sorted(old.base.ALPHABET);counts=Counter();cs=[Counter(),Counter()]
    for i in range(1000):
        w=''.join(rng.choices(alphabet,weights=[1+(j%5) for j in range(len(alphabet))],k=rng.randrange(2,11)));n=1+i%4;counts[w]+=n;cs[i%2][w]+=n
    texts=[''.join(rng.choices(alphabet,k=48)) for _ in range(50)];rules={'S':[[c] for c in alphabet[:19]]+[[a,b] for a,b in zip(alphabet[:10],alphabet[1:11])]};dfa=grammar.compile_rules(rules,'S')
    # Positive arbitrary span factors for computational sizing only, no claim
    # these invented coefficients normalize an unconditional grammar wordlaw.
    cert=[{'FULL':dict(Z=.3,escape=.2),'ALPHA':dict(Z=.8,escape=.4)}]*2
    return alphabet,counts,cs,texts,dfa,cert


def main(audit):
    phase='auditor' if audit else 'producer';out=ROOT/f'results/E1521/{phase}_cost.json';assert not out.exists();progress=ROOT/f'logs/E1521/{phase}_cost_progress.jsonl';start=time.monotonic();peak=0
    try:
        alphabet,counts,classes,texts,dfa,cert=fixture();components=[old.ProfileLaw(counts,c,alphabet,audit) for c in classes];records=[]
        with progress.open('x',encoding='utf8') as f:
            for i,text in enumerate(texts):
                assert time.monotonic()-start<120,'OWNED_TIME_CAP';size=working_set();peak=max(peak,size);assert size<=1024**3,'OWNED_MEMORY_CAP'
                tables=core.span_tables(text,components,dfa,cert,audit);values={m:core.assess(W,[log(.4),log(.6)],list(range(6,48,6)),audit) for m,W in tables.items()};record=dict(index=i,values=values);records.append(record);f.write(json.dumps(record,sort_keys=True)+'\n');f.flush()
        seconds=time.monotonic()-start;forecast=seconds*2257/50;assert seconds<=120,'OWNED_TIME_CAP';result=dict(phase=phase,seconds=seconds,forecast_native_score_seconds=forecast,cost_admitted=forecast<=300,peak_working_set_bytes=peak,invented_strings=50,literal_length=48,K=8,records=records,sourcepayload_reads=0,input_fixture_sha256=sha256(old.encode([alphabet,counts,classes,texts,dfa,cert])).hexdigest())
        if audit:
            original=json.loads((ROOT/'results/E1521/producer_cost.json').read_text());assert original['input_fixture_sha256']==result['input_fixture_sha256'];result['maximum_replay_delta']=compare(original['records'],records)
        assert len(json.dumps(result))<32*1024**2;out.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='records'}))
    except BaseException:
        (ROOT/f'logs/E1521/{phase}_cost_original_failure.txt').write_text(traceback.format_exc());raise


if __name__=='__main__':main('--audit' in sys.argv)
