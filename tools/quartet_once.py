"""One invented challenge. Exclusive commitment of decisions before any grading."""
from pathlib import Path
from hashlib import sha256
from collections import Counter,defaultdict
from itertools import accumulate
from fractions import Fraction
import ctypes,json,sys,time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import quartet_reader as R

DOMAIN='paired-ambiguity-exchange-v1'
TARGET=ROOT/'reports'/'QUARTET_COUNTS.json'


def digest(obj):
    def normalize(x):
        if isinstance(x,dict):
            return [[normalize(k),normalize(x[k])] for k in sorted(x)]
        if isinstance(x,(set,frozenset)):
            return [normalize(v) for v in sorted(x)]
        if isinstance(x,(list,tuple)):
            return [normalize(v) for v in x]
        return x
    return sha256(json.dumps(normalize(obj),separators=(',',':')).encode()).hexdigest()


def inventory(data,fit,guard):
    # Independent vote audit from reverse path intersections and ordered slices.
    by_piece=defaultdict(set)
    votes=defaultdict(set)
    traces={p:R.verify(p,fit) for p in set(p for p,t in data)}
    guard()
    for p,t in data:
        n,S=traces[p]
        if n==1 and len(S)+1==len(t):
            a=b=0
            for symbol,(i,j) in zip(t,sorted(S)+[tuple(map(len,p))],strict=True):
                piece=p[0][a:i],p[1][b:j]
                assert piece in fit
                votes[piece].add(symbol)
                by_piece[piece].add(p)
                a,b=i,j
    return {u:next(iter(v)) for u,v in votes.items() if len(v)==1 and len(by_piece[u])>=2}


def predict(F,triples,test,wrong,D,guard):
    # Only paired training types cross the fitting interface, before third training.
    book,meta=R.train_pairs(F,guard)
    seal=digest(book)
    other,altered=R.train_pairs(wrong,guard)
    bridge,census=R.learn_third(book,triples,guard)
    assert bridge==inventory(triples,book,guard) and digest(book)==seal
    pred={k:R.read(test,b,guard) for k,b in [('learned',book),('broken',other),('oracle',D)]}
    pred['diagonal']=R.diagonal(test,tuple(set(c for p in F for c in p[i]) for i in (0,1)))
    pred['isolated']={p:(0,frozenset()) for p in test}
    text={p:R.forecast(p,*v,bridge) for p,v in pred['learned'].items()}
    sides=[]
    for i in range(2):
        mono=sorted({p[i] for p in F})
        sides.append(R.solo(mono,{p[i] for p in test},{t[i] for t in D},guard))
    return dict(paired=pred,third=text,solo=sides,book=book,broken=other,
                em=meta,broken_em=altered,correspondence=bridge,fit_votes=census)


def prepare(family,domain,nfit,nq,guard):
    triples,groups,D,key,skips=R.draw(family,domain,nfit,nq,guard)
    answers=[r for rows in groups for r in rows]
    F=R.shuffled_unique((p for p,t in triples),(domain,family,'fit order'))
    Q=R.shuffled_unique((p for p,S,t in answers),(domain,family,'held order'))
    G=R.shuffled_unique(triples,(domain,family,'third order'))
    assert len(G)==len(triples) and not set(F)&set(Q)
    disrupted=tuple(R.disrupt(F,(domain,family,'fit')))
    swaps=dict(zip(Q,R.disrupt(Q,(domain,family,'held')),strict=True))
    test=R.shuffled_unique((*Q,*swaps.values()),(domain,family,'query order'))
    assert len(set(disrupted))==len(F) and len(set(swaps.values()))==len(Q)
    guesses=predict(F,G,test,disrupted,frozenset(D),guard)
    return guesses,(groups,triples,D,key,skips,F,disrupted,swaps)


def mode_bound(rows,which):
    g=defaultdict(Counter)
    for p,S,t in rows:
        g[tuple(p[i] for i in which),len(t)][(tuple(sorted(S)) if len(which)==2 else
                        tuple(sorted(c[which[0]] for c in S)))]+=1
    h=defaultdict(Counter)
    for p,S,t in rows:
        h[tuple(p[i] for i in which),len(t)][t]+=1
    return [sum(max(a.values()) for a in v.values()) for v in (g,h)]


def summarize(rows,choices,side=None):
    d=Counter()
    for p,S,t in rows:
        truth=S if side is None else frozenset(z[side] for z in S)
        n,C=choices(p,t)
        d['total']+=1
        d['no_path']+=n==0
        d['multiple']+=n>1
        d['exact']+=n==1 and C==truth
        d['wrong']+=n==1 and C!=truth
        d['true']+=len(truth)
        d['proposed']+=len(C)
        d['correct']+=len(truth&C)
    assert d['total']==d['no_path']+d['multiple']+d['exact']+d['wrong']
    assert d['true']==sum(len(t)-1 for p,S,t in rows)
    return dict(d)


def grade(family,guess,private,guard):
    groups,triples,D,key,skips,F,altered,swaps=private
    truth=[z for G in groups for z in G]
    expected=len(truth)
    actual=set(swaps)
    changed={p for p,q in swaps.items() if p!=q}
    false=[swaps[p] for p in changed if guess['paired']['oracle'][swaps[p]][0]==0]
    assert not (set(false)&(set(F)|actual))
    altered_changed=[q for p,q in zip(F,altered) if p!=q]
    legal_train=sum(n>0 for n,S in R.read(altered_changed,set(D),guard).values())
    result=dict(training=len(F),draw_rejects=skips,held=len(actual),
                changed=len(changed),invalid=len(false),changed_legal=len(changed)-len(false),
                collision_fit=len(set(swaps.values())&set(F)),collision_held=len({swaps[p] for p in changed}&actual),
                changed_training=len(altered_changed),training_legal=legal_train,
                training_test_collision=len(set(altered)&actual),votes=guess['fit_votes'],
                correspondence_correct=sum(guess['correspondence'].get(piece)==z for piece,z in zip(D,key)))
    for arm,meta in [('book','em'),('broken','broken_em')]:
        r=guess[arm]
        result[arm]=dict(guess[meta],true=len(set(D)&r),extra=len(r-set(D)),missing=len(set(D)-r))
    ceilings=[mode_bound(truth,i) for i in ((0,),(1,),(0,1))]
    result['ceilings']=ceilings
    result['within']=[mode_bound(groups[0],i) for i in ((0,),(1,),(0,1))]
    for G in groups:
        assert [mode_bound(G,i) for i in ((0,),(1,),(0,1))]==(
            [[2,2],[2,1],[2,2]] if family=='R' else [[2,2],[2,2],[4,4]])
    result['joint']={}
    for name,pred in guess['paired'].items():
        d=summarize(truth,lambda p,t:pred[p])
        d['false']=sum(pred[p][0]==1 for p in false)
        d['false_supported']=sum(pred[p][0]>0 for p in false)
        result['joint'][name]=d
    result['solo']=[]
    for i,(pred,sizes) in enumerate(guess['solo']):
        r={'inventory':sizes}
        for meth in ['count','fewest','shortest','learned','learned_fewest']:
            def read(p,t):
                v=pred[p[i]][meth]
                return v[len(t)] if meth=='count' else v
            r[meth]=summarize(truth,read,i)
            assert r[meth]['exact']<=ceilings[i][0]
        assert r['count']['multiple']==expected
        result['solo'].append(r)
    predicted=guess['third']
    calls=sum(predicted[p] is not None for p,S,t in truth)
    right=sum(predicted[p]==t for p,S,t in truth)
    assert right<=ceilings[2][1]
    result['third']=[right,calls-right,expected-calls]
    paired=guess['paired']['learned']
    z=result['joint']['learned']
    true_path=Counter()
    quartet=[]
    for G in groups:
        stats=[0]*6
        for p,S,t in G:
            n,C=paired[p]
            oracle=guess['paired']['oracle'][p]
            assert oracle[0] and oracle[1]<=S
            assert (oracle==(1,S)) if family!='R' else (oracle[0]>1 and oracle[1]<S)
            path=list(zip(*R.pieces(p,S)))
            assert tuple(key[D.index(u)] for u in path)==t
            has=all(u in guess['book'] for u in path)
            if has:
                assert n>=1 and C<=S
            true_path['missing']+=not has
            true_path['multiple_with_truth']+=has and n>1
            outcome=int(n==1 and C==S),int(n==1),int(predicted[p]==t),int(predicted[p]!=None),len(S&C),len(C)
            stats=[u+v for u,v in zip(stats,outcome)]
            if n==1:
                boundaries=[(0,0),*sorted(C),tuple(map(len,p))]
                path2=[(p[0][a:b],p[1][i:j]) for (a,i),(b,j) in zip(boundaries,boundaries[1:])]
                assert all(u in guess['book'] for u in path2)
                mapped=[guess['correspondence'].get(u) for u in path2]
                assert predicted[p]==(tuple(mapped) if None not in mapped else None)
            else:
                assert predicted[p] is None
        quartet.append(stats)
    assert list(map(sum,zip(*quartet)))==[z['exact'],z['exact']+z['wrong'],right,calls,z['correct'],z['proposed']]
    assert true_path['missing']+true_path['multiple_with_truth']+z['exact']==expected
    result['true_path']=dict(true_path)
    result['quartets']=quartet
    result['histograms']=[dict(Counter(row[i] for row in quartet)) for i in range(4)]
    if family!='R':
        result['gate']=[expected>=100,5*z['exact']>=4*expected,z['proposed']>0 and 20*z['correct']>=19*z['proposed'],
                        4*z['correct']>=3*z['true'],len(false)>=100,20*z['false']<=len(false)]
        result['third_gate']=[5*right>=4*expected,4*(right-expected//2)>=expected]
    else:
        result['gate']=[20*(z['exact']+z['wrong'])<=expected]
        result['third_gate']=[20*calls<=expected]
    guard()
    return result


def peak():
    from ctypes import wintypes
    class Memory(ctypes.Structure):
        _fields_=[('size',wintypes.DWORD),('fault',wintypes.DWORD),('peak',ctypes.c_size_t),('rest',ctypes.c_size_t*7)]
    m=Memory()
    m.size=ctypes.sizeof(m)
    assert ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(ctypes.windll.kernel32.GetCurrentProcess()),
                                                   ctypes.byref(m),m.size)
    assert m.peak>0
    return m.peak


def run(small):
    start=time.monotonic()
    def guard():
        if time.process_time()>=120 or time.monotonic()-start>=240 or peak()>=768*2**20:
            raise TimeoutError
    assert sys.flags.isolated and sys.dont_write_bytecode
    import numpy as np
    assert np.__version__=='2.3.2'
    def write(path,data):
        b=(json.dumps(data,sort_keys=True,separators=(',',':'))+'\n').encode()
        assert len(b)<2**20
        if small:
            return
        with path.open('xb') as f:
            assert f.write(b)==len(b)
        assert path.read_bytes()==b
    size=(300,6) if small else (2000,100)
    seed='toy only' if small else DOMAIN
    write(TARGET.with_suffix('.start'),dict(domain=seed,size=size))
    predictions={}
    truth={}
    hashes={}
    for family in R.FAMILIES:
        pred,private=prepare(family,seed,*size,guard)
        predictions[family]=pred
        truth[family]=private
        hashes[family]=digest(pred)
        print(family,'decisions recorded',flush=True)
    write(TARGET.with_suffix('.predictions'),hashes)
    results={}
    for family in R.FAMILIES:
        assert hashes[family]==digest(predictions[family])
        results[family]=grade(family,predictions[family],truth[family],guard)
        print(family,'checked',flush=True)
    guard()
    results['resources']=[time.process_time(),peak()]
    results['cuts']=all(all(results[f]['gate']) for f in R.FAMILIES)
    results['third']=all(all(results[f]['third_gate']) for f in R.FAMILIES)
    results['supported']=all(results[f]['invalid']>=100 for f in ('A','B'))
    write(TARGET,results)
    print(results['resources'])


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in (['toy'],['challenge']):
        raise SystemExit(1)
    run(sys.argv[1]=='toy')
