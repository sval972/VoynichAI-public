"""No manuscript values: known synthetic books on a frozen physical sheet/line-size design."""
from collections import defaultdict
from pathlib import Path
from random import Random
import json
from tools.length_edit_stat import stratum,add,summarize
from tools.three_stock_bounds import units

OUT=Path("results/feasibility/length_edits")
ALPH=("a","e","i","o","d","k","r","s","y","ch","sh","cth")
def panel(frame,regime,book):
    rng=Random(2392000+100*regime+book)
    arms={w+u:(defaultdict(lambda:[[0]*6 for _ in range(4)]),defaultdict(int)) for w in ("it","zl") for u in ("raw","group")}
    def word():return [rng.choice(ALPH) for _ in range(rng.choice((3,4,7,8)))]
    for sheet,_,_,_,_,length in frame:
        n=max(length-3,0)
        for k in (n//2,n-n//2):
            if k<2:continue
            sample=[word() for _ in range(k)]
            if regime==1:
                for i in range(rng.randrange(2),k-1,2):
                    a=sample[i].copy();j=rng.randrange(len(a));op=rng.randrange(4)
                    if op==1:a[j]=rng.choice([c for c in ALPH if c!=a[j]])
                    if op>=2:a[j:j]=[rng.choice(ALPH) for _ in range(op-1)]
                    sample[i+1]=a
            if regime==2 and rng.random()<.25:sample.sort(key=len)
            second=[]
            for a in sample:
                b=a.copy()
                if rng.random()<.06:b[rng.randrange(len(b))]=rng.choice(ALPH)
                if rng.random()<.02:b.insert(rng.randrange(len(b)+1),rng.choice(ALPH))
                second.append(b)
            for w,seq in (("it",sample),("zl",second)):
                raw=["".join(v) for v in seq]
                for u,reading in (("raw",raw),("group",[units(v,True) for v in raw])):
                    table,sup=stratum([reading],False)
                    agg,counts=arms[w+u]
                    add(agg[sheet],table);counts[sheet]+=sup
    answers={}
    for key,(tables,support) in arms.items():
        ans=summarize(tables,support);del ans['leave_one_out']
        answers[key]=ans
    return answers
def run():
    frame=json.loads((OUT/'frame.json').read_bytes())['lines']
    for mode in range(3):
        p=OUT/f'synthetic_{mode}.json'
        if p.exists():continue
        answers=[panel(frame,mode,i) for i in range(24)]
        p.write_text(json.dumps(answers,indent=1)+'\n')
        print(mode,sum(all(a['admit'] for a in book.values()) for book in answers),flush=True)
if __name__=='__main__':run()
