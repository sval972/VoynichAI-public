"""Invented bounded scale test. No file inputs, no keys supplied to optimizer."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from collections import Counter
from itertools import accumulate
import json
import random
import time
import hashlib
import string_price as prices
import string_price_audit as audit
import fragment_price as damaged
import fragment_price_check as check
import free_hull_limits as guard

DEN=100000
OUTPUT=Path(__file__).resolve().parents[1]/'results/preparation/fragment_scale'
ARMS=('literal','rare','verbose','repeated')
SEED=202612160943


def invented(m,arm,seed):
    rng=random.Random(seed)
    initial=list(range(20))
    rng.shuffle(initial)
    first=[bytes(initial[i:i+5]) for i in range(0,20,5)]
    vocab=[bytes(rng.choices(range(20),weights=[1+(j%4) for j in range(20)],
                             k=rng.randrange(3,11))) for _ in range(240)]
    ids=rng.choices(range(240),weights=[1+int(i<60)*3+int(i<12)*5 for i in range(240)],k=m-4)
    words=first+[vocab[i] for i in ids]
    if arm=='rare':
        i=next(i for i,w in enumerate(words) if 7 in w)
        words[i]=words[i].replace(bytes([7]),bytes([20,7]),1)
    elif arm=='verbose':
        words=[b''.join(bytes([20,x]) if x<12 else bytes([x]) for x in w) for w in words]
    elif arm=='repeated':
        words=[b''.join(bytes([x,x]) for x in w) for w in words]
    else:
        assert arm=='literal'
    # Labels have no semantic value. Apply one bijection per channel and size.
    labels=list(range(256))
    random.Random(seed+ARMS.index(arm)+m).shuffle(labels)
    return [w.translate(bytes(labels)) for w in words]


def feasible(words,budget):
    # Begin with singletons. Greedily merge a disjoint adjacent pair, accounting
    # for entries which disappear. Stop after 24 merges or when none fits.
    cuts=[[bytes([x]) for x in w] for w in words]
    for _ in range(24):
        used=Counter(t for row in cuts for t in row)
        gain=Counter()
        for row in cuts:
            prev=None
            for i,(a,b) in enumerate(zip(row,row[1:])):
                if a==b and prev==i:
                    continue
                gain[a,b]+=1
                prev=i+1 if a==b else None
        def allowed(pair):
            a,b=pair
            freed=sum(used[v]==pair.count(v)*gain[pair] for v in set(pair))
            return len(used)-freed+int(a+b not in used)<=budget
        chosen=min((pair for pair in gain if allowed(pair)),key=lambda pair:(-gain[pair],pair),default=None)
        if chosen is None:
            break
        new=[]
        for row in cuts:
            out=[]
            i=0
            while i<len(row):
                if i+1<len(row) and (row[i],row[i+1])==chosen:
                    out.append(row[i]+row[i+1])
                    i+=2
                else:
                    out.append(row[i])
                    i+=1
            new.append(out)
        assert sum(map(len,cuts))-sum(map(len,new))==gain[chosen]
        cuts=new
    return cuts


def grid(words,n):
    tape=b''.join(words)
    yield [DEN]*len(tape)
    counts=Counter(tape)
    for bps in (2,5,10,20,40,80,160,320,640,1280):
        for flat in (False,True):
            add={x:DEN*len(tape)*bps//(10000*max(q,len(tape)//(8*n))) if not flat
                 else DEN*n*bps//10000 for x,q in counts.items()}
            yield [DEN+add[x] for x in tape]


def candidates(words,issues):
    table=prices.index(words)
    n=len(set(b''.join(words)))
    out={key:[] for key in issues}
    for pid,p in enumerate(grid(words,n)):
        prefix=list(accumulate(p,initial=0))
        gains=sorted((prices.bid(prefix,DEN,item)[-1] for item in table),reverse=True)
        for k,b,c in issues:
            regular=sum(p)-sum(gains[:k])
            a,e=damaged.discounts(words,p,DEN,b,c)
            alt=sum(p)-sum(gains[:k+b+2*c])
            out[k,b,c].append((regular-a-e-c*DEN,alt-c*DEN))
    return out


def compare(words):
    # Neither source, channel nor original size in latent units enters this function.
    n=len(set(b''.join(words)))
    m=len(words)
    length=sum(map(len,words))
    alloc=(m+99)//100
    issues=[(k,b,b) for k in (n,n+2) for b in (0,1,alloc)]
    assert len(set(issues))==6
    start=time.process_time()
    values=candidates(words,issues)
    cuts={k:feasible(words,k) for k in (n,n+2)}
    mid=time.process_time()
    upper={k:audit.tiling(words,k,parsing) for k,parsing in cuts.items()}
    digest={k:hashlib.sha256(json.dumps([[len(t) for t in row] for row in v],
                     separators=(',',':')).encode()).hexdigest() for k,v in cuts.items()}
    results=[]
    for key in issues:
        k,b,c=key
        rows=values[key]
        maxima=[max(range(len(rows)),key=lambda j:rows[j][col]) for col in (0,1)]
        checked={}
        for j,p in enumerate(grid(words,n)):
            if j in {0,*maxima}:
                checked[j]=check.verify(words,k,p,DEN,b,c,*rows[j])
        opt=[checked[j][i] for i,j in enumerate(maxima)]
        simple=max(m-c,*checked[0])
        lb=max(simple,*opt)
        assert 0<simple<=lb<=upper[k]<=length
        results.append(dict(K=k,b=b,c=c,p1=list(checked[0]),optimized=opt,
                            price_indices=maxima,lower=lb,feasible=upper[k],
                            excludes_quarter=5*lb>4*length))
    return dict(N=length,n=n,items=m,types=len(set(words)),rows=results,
                tiling_length_sha256=digest,solver_cpu=round(mid-start,5),verify_cpu=round(time.process_time()-mid,5),
                resources=guard.check())


def test():
    # Independent pilot domain and size, never a prefix of the scale supplies.
    for label in ARMS:
        record=compare(invented(108,label,83252))
        print('pilot resources',label,record['solver_cpu'],record['verify_cpu'],record['resources'])
    # Additional greedy-witness checks for odd runs and fixed alphabets.
    for w in (b'aaaaa',b'abbaabbab',b'abcabcabc'):
        for k in range(3,7):
            audit.tiling([w,w],k,feasible([w,w],k))


def run(m,arm):
    assert m in (315,1154) and arm in ARMS
    OUTPUT.mkdir(exist_ok=True)
    dest=OUTPUT/f'{m}-{arm}.json'
    assert not dest.exists()
    with dest.with_suffix('.start').open('xb') as f:
        f.write(b'1')
    words=invented(m,arm,SEED)
    record=compare(words)
    assert record['n']==20+int(arm in ('rare','verbose'))
    data=json.dumps(record,sort_keys=True,separators=(',',':')).encode()
    assert len(data)<8192
    with dest.open('xb') as f:
        f.write(data)
    assert dest.read_bytes()==data
    print(m,arm,hashlib.sha256(data).hexdigest(),record['resources'])


if __name__=='__main__':
    assert __debug__ and sys.flags.isolated and sys.dont_write_bytecode
    stop=guard.start()
    if sys.argv[1:]==['test']:
        test()
    else:
        run(int(sys.argv[1]),sys.argv[2])
    stop.set()
