"""Fixed Irish wrap control. Anonymous local outputs only."""
from collections import Counter,defaultdict
from pathlib import Path
from hashlib import sha256
from math import prod,fsum
from functools import lru_cache
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
import irish_prefix_discovery as m

OUT=m.OUT.parent/'irish_wrap'
LIMIT=48


def parse(raw):
    edges,txt,_=m.inputs(raw)
    assert [len(txt[p]) for p in 'NA']==[2019,1986]
    runs={p:[] for p in 'NA'}
    counts={p:Counter() for p in 'NA'}
    for sid,sentence in enumerate(raw.decode().rstrip('\n').split('\n\n'),906):
        p='N' if sid<=2924 else 'A'
        c=counts[p]
        c['sentences']+=1
        run=[]
        for j,line in enumerate(sentence.splitlines()[2:],1):
            f=line.split('\t')
            w=m.norm(f[1])
            c['tokens']+=1
            reason=m.barrier(w,f[9])
            if reason:
                c[reason]+=1
                run=[]
                continue
            if not run:
                run=[]
                runs[p].append((sid,j,run))
            run.append(w)
            c['ordinary']+=1
            if 'SpaceAfter=No' in f[9].split('|'):
                run=[]
    for p,v in runs.items():
        assert [(s,i+j,x,y) for s,i,L in v for j,(x,y) in enumerate(zip(L,L[1:]),1)]==edges[p]
        counts[p].update(dict(runs=len(v),single=sum(len(L)==1 for s,i,L in v),
                              edges=len(edges[p]),represented=len({s for s,i,L in v})))
    assert sum(c['edges'] for c in counts.values())==74618
    return runs,counts


def pack(words,offset=48,width=len,cap=48):
    assert 0<offset<=cap
    current=[]
    left=offset
    for w in words:
        n=width(w)
        if n>cap:
            if current:
                yield 'interrupted',current
            yield 'overlong',[w]
            current=[]
            left=offset
            continue
        if n+bool(current)>left:
            yield ('wrapped' if current else 'skip'),current
            current=[]
            left=cap
        left-=n+bool(current)
        current.append(w)
    if current:
        yield 'forced',current


@lru_cache(None)
def absence(n,f,k):
    assert 0<=k<=n and 0<=f<=n
    if n-f<k:
        return 0.
    return prod((n-k-i)/(n-i) for i in range(f))


def inventory(runs,k=3000):
    freq=Counter(w for _,_,v in runs for w in v)
    n=freq.total()
    assert n>=k
    return {x:absence(n,y,k) for x,y in freq.items()}


def variance(v):
    n=len(v)
    mu=fsum(v)/n
    return (n/(n-1))**2*fsum((q-mu)**2 for q in v)/n


def measure(line,stock):
    end=line[-1]
    v=[stock.get(w,1.) for w in line[1:-1] if len(w)==len(end)]
    if not v:
        return None
    q=stock.get(end,1.)
    return (q,fsum(v)/len(v),len(v),any(x!=q for x in v),variance(v+[q]))


def summarize(z):
    n=len(z)
    delta=fsum(x-y for x,y,*_ in z)
    result=dict(scored=n,candidates=sum(t[2] for t in z),unequal=sum(t[3] for t in z),
                sum_gap=delta,final=None,body=None,gap=None,variance=None)
    if n:
        result.update(final=fsum(t[0] for t in z)/n,body=fsum(t[1] for t in z)/n,
                      gap=delta/n,variance=fsum(t[4] for t in z)/(n*n))
    return result


def evaluate(runs,stock,offset,details=False):
    buckets=defaultdict(list)
    totals=Counter()
    losses=defaultdict(Counter)
    support=defaultdict(set)
    allwords=0
    for sid,i,L in runs:
        for kind,v in pack(L,offset):
            totals[kind]+=1
            allwords+=len(v)
            if kind not in ('wrapped','forced') or (kind=='forced' and not details):
                continue
            if len(v)<3:
                losses[kind]['short']+=1
                continue
            row=measure(v,stock)
            if row is None:
                losses[kind]['unmatched']+=1
            else:
                buckets[kind].append(row)
                support[kind].add((sid,i))
    assert allwords==sum(len(L) for s,i,L in runs)
    def report(k):
        summary=summarize(buckets[k])
        assert totals[k]==summary['scored']+losses[k].total()
        return dict(summary,lines=totals[k],short=losses[k]['short'],unmatched=losses[k]['unmatched'],
                    runs=len(support[k]),sentences=len({t[0] for t in support[k]}))
    if details:
        return dict(wrapped=report('wrapped'),forced=report('forced'),
                    **{k:totals[k] for k in ('interrupted','skip','overlong')})
    s=report('wrapped')
    return dict(scored=s['scored'],sum_gap=s['sum_gap'],gap=s['gap'],skips=totals['skip'])


def run(receiver):
    assert receiver in ('N','A')
    raw=m.TRAIN.read_bytes()
    assert sha256(raw).hexdigest()==m.DIGEST
    runs,counts=parse(raw)
    donor='N' if receiver=='A' else 'A'
    train=inventory(runs[donor])
    test=runs[receiver]
    stats=evaluate(test,train,LIMIT,True)
    offsets=[evaluate(test,train,k) for k in range(1,LIMIT+1)]
    assert stats['wrapped']['sum_gap']==offsets[-1]['sum_gap']
    rates=[z['gap'] for z in offsets if z['scored']]
    den=sum(z['scored'] for z in offsets)
    supported=stats['wrapped']['scored']>=150 and stats['wrapped']['unequal']>=50
    obj=dict(donor=donor,receiver=receiver,types=len(train),counts=counts,stats=stats,offsets=offsets,
             supported=supported,pooled=fsum(z['sum_gap'] for z in offsets)/den if den else None,
             den=den,range=[min(rates),max(rates)] if rates else None)
    OUT.mkdir(exist_ok=True)
    path=OUT/(receiver+'.json')
    raw=(json.dumps(obj,indent=1,sort_keys=True)+'\n').encode()
    if path.exists():
        assert path.read_bytes()==raw
    else:
        with path.open('xb') as handle:
            handle.write(raw)
    print(receiver,sha256(raw).hexdigest(),len(raw))


if __name__=='__main__':
    assert __debug__
    run(sys.argv[1])
