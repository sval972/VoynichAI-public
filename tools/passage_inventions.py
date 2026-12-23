"""No source text. Matched miniature layouts for E2420."""
import sys,json
from pathlib import Path
import numpy as np
from collections import Counter,defaultdict
from itertools import combinations
sys.path.insert(0,str(Path(__file__).resolve().parent))
import passage as p
import passage_verify as v
def corpus(case,rep):
    rng=np.random.default_rng([2420,20261221,case,rep])
    stock=['a'+chr(98+i//16)+chr(102+i%16//4)+chr(110+i%4)+'a' for i in range(32)]
    cells=rng.integers(0,32,size=(400,8))
    if case==1:cells[:,:4]=np.where(rng.random((400,4))<.9,np.arange(4),cells[:,:4])
    lines=[''.join(stock[i] for i in row) for row in cells]
    designated=[]
    pool=list(range(400))
    for _ in range([0,0,2,10][case]):
        x=int(rng.choice(pool))
        pool.remove(x)
        y=int(rng.choice([t for t in pool if t//50!=x//50]))
        pool.remove(y)
        lines[y]=lines[y][:7]+lines[x][7:22]+lines[y][22:]
        designated.append(tuple(sorted((x,y))))
    cuts=[[0,*list(np.arange(5,40,5)+rng.choice([-1,1],size=7)),40] for _ in lines]
    def split(t,divs):return [[s[i:j] for i,j in zip(a,a[1:])] for s,a in zip(t,divs)]
    letters=sorted(set(''.join(stock)))
    noisy=[''.join(str(rng.choice([x for x in letters if x!=ch])) if rng.random()<.02 else ch for ch in s) for s in lines]
    return set(designated),[split(lines,[range(0,41,5)]*400),split(lines,cuts),split(noisy,cuts)]
def analyze(k,case,rep,pairs,bank):
    lines=list(map(''.join,bank))
    qs=[i//50 for i in range(400)]
    pages=[i//25 for i in range(400)]
    target={i for pair in pairs for i in pair}
    index=p.index(lines,qs)
    edges=set()
    largest=0
    for key,occ in v.position_index(lines).items():
        if index[key[::-1]].bit_count()>1:
            ids=set(i for i,j in occ)
            largest=max(largest,len(ids))
            edges.update((a,b) for a,b in combinations(sorted(ids),2) if qs[a]!=qs[b])
    hits=p.hits(lines,qs,index)
    assert {i for i,h in enumerate(hits) if h}=={i for a in edges for i in a}
    intended=sum(lines[a][7:22]==lines[b][7:22] for a,b in pairs)
    assert intended<=len(pairs&edges)
    if k!=2:assert intended==len(pairs)
    out=dict(lines=sum(bool(x) for x in hits),intended=intended,recovered=len(pairs&edges),
        unrelated=len(edges-pairs),spill=sum(bool(target.intersection(ab)) for ab in edges-pairs),
        largest=largest)
    bins=p.blocks(bank,pages)
    out['movable']=len(set(i for slots in bins for i,j in slots))
    plans=list(map(p.graph,lines))
    for arm in p.ARMS:
        values=[]
        for j in range(10):
            rng=p.random.Random(p.seed('toy'+str(case)+'-'+str(rep),arm,j))
            sample=p.words(bank,bins,rng) if arm=='word' else [p.tri(t,g,rng) for t,g in zip(lines,plans)]
            if arm=='word':v.preserved(lines,bank,pages,sample,arm)
            values.append(sum(bool(x) for x in p.hits(sample,qs,index)))
        out[arm]=sum(values)/10
    return out,edges
if __name__=='__main__':
    assert __debug__
    results={}
    for case in range(4):
        cases=[]
        for rep in range(20):
            pairs,banks=corpus(case,rep)
            sets=[analyze(k,case,rep,pairs,b) for k,b in enumerate(banks)]
            assert sets[0][1]==sets[1][1]
            assert all(sets[0][0][x]==sets[1][0][x] for x in sets[0][0] if x not in ('word','movable'))
            cases.append([s for s,e in sets])
        results[case]=cases
        for k in range(3):
            print(case,k,{key:round(sum(a[k][key] for a in cases)/20,3) for key in cases[0][k]},flush=True)
        (p.P/f'synthetic{case}.json').write_bytes(p.encode(cases))
