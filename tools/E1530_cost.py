"""One new owned scoring+39-generation cost pass per phase; no native inputs."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
from random import Random
import json,sys,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1530_math as core,E1480 as old,E1498 as metrics
from tools.E1520 import compare
from tools.E1519_cost import working_set
base,encode=old.base,old.encode;OUT='results/E1530';REG='data/metadata/E1530_registration.json'


def fixture():
    rng=Random(1530000);alphabet=sorted(base.ALPHABET);common=Counter();classes=[Counter(),Counter()]
    def word():return ''.join(rng.choices(alphabet,weights=[1+i%7 for i in range(len(alphabet))],k=rng.randrange(2,11)))
    for i in range(1000):
        w=word();n=1+i%4;common[w]+=n;classes[i%2][w]+=n
    tails=[]
    for i in range(50):
        root=word();tail=[]
        for j in range(8):
            if i%3==0:w=word()
            elif j%3==0:w=root
            else:
                k=rng.randrange(len(root));others=[x for x in alphabet if x!=root[k]];w=root[:k]+others[rng.randrange(len(others))]+root[k+1:]
            tail.append(w)
        tails.append(tail)
    return alphabet,common,classes,tails


def main(audit):
    reg=base.load(REG);assert all(base.sha(p)==h for p,h in reg['bindings'].items());ph='auditor' if audit else 'producer';base.write(OUT+f'/{ph}_cost_started.json',dict(source_reads=0));start=time.monotonic();peak=0
    def budget():
        nonlocal peak
        assert time.monotonic()-start<120,'OWNED_TIME_CAP';peak=max(peak,working_set());assert peak<1024**3,'OWNED_MEMORY_CAP'
    try:
        alphabet,counts,classes,tails=fixture();parents=[core.Depletion(old.ProfileLaw(counts,c,alphabet,audit),audit) for c in classes];records=[];cohorts=[];plans=[]
        with (ROOT/f'logs/E1530/{ph}_cost_progress.jsonl').open('x',encoding='utf8') as progress:
            def checkpoint(r):progress.write(encode(r).decode());progress.flush();assert progress.tell()<16*1024**2
            for i,ws in enumerate(tails):
                budget();values=core.all_prefixes(ws,parents);record=dict(index=i,prefixes=values);records.append(record);checkpoint(dict(stage='PREFIX_COMPLETE',index=i))
            for d in range(39):
                rng=Random(1531000+d);pages=[rng.randrange(2) for _ in range(5)];hashes={law:sha256() for law in ('profile','replace','depletion')};counts_by_law={law:[0]*9 for law in hashes};plan=[]
                for i,ws in enumerate(tails):
                    budget();z=pages[i//10];p=parents[z];firstseed,parentseed=rng.getrandbits(64),rng.getrandbits(64);seeds=[rng.getrandbits(64) for _ in range(len(ws)-1)];first=p.component.draw(Random(firstseed));u=core.draw_H(first,p,Random(parentseed),audit);plan.append(dict(line=i,page=i//10,profile=z,firstseed=firstseed,parentseed=parentseed,futureseeds=seeds))
                    for law,h in hashes.items():
                        output=core.draw_future(first,u,p,seeds,law,audit);assert len(output)==len(ws) and output[0]==first;h.update(encode([i,output]));counts_by_law[law]=[a+b for a,b in zip(counts_by_law[law],metrics.moments(output),strict=True)]
                    p.reset_outgoing()
                row=dict(draw=d,cohort_hashes={law:h.hexdigest() for law,h in hashes.items()},integer_metrics=counts_by_law);cohorts.append(row);plans.append(dict(draw=d,page_classes=pages,lines=plan));checkpoint(row|dict(stage='GENERATION_COMPLETE'))
        budget();seconds=time.monotonic()-start;forecast=seconds*2257/50;result=dict(phase=ph,source_reads=0,seconds=seconds,forecast_full_native_seconds=forecast,cost_admitted=forecast<=1200,peak_working_set_bytes=peak,fixture_sha256=sha256(encode([alphabet,counts,classes,tails])).hexdigest(),fixture=dict(alphabet=alphabet,counts=counts,classes=classes,tails=tails),prefix_records=records,cohorts=cohorts,seed_plans=plans,root_cache_sizes=[len(p.words) for p in parents],direct_remaining_calls=sum(p.direct_remaining_calls for p in parents),outside_roundoff=max(p.outside_roundoff for p in parents));maximum=None
        if audit:
            other=base.load(OUT+'/producer_cost.json');assert other['fixture_sha256']==result['fixture_sha256'];maximum=compare({k:result[k] for k in ('prefix_records','cohorts','seed_plans')},{k:other[k] for k in ('prefix_records','cohorts','seed_plans')});result['maximum_replay_delta']=maximum
        assert len(encode(result))<32*1024**2;base.write(OUT+f'/{ph}_cost.json',result);print(json.dumps({k:v for k,v in result.items() if k not in ('fixture','prefix_records','cohorts','seed_plans')}))
    except BaseException as error:base.write(OUT+f'/{ph}_cost_original_failure.json',dict(error_type=type(error).__name__,error=str(error),remaining_owned_cost_passes_retired=True,source_reads=0));raise


if __name__=='__main__':main('--audit' in sys.argv)
