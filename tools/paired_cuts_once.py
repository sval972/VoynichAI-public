"""Local controls. Aggregate outputs, no manuscript input and no vocabulary disclosure."""
from pathlib import Path
import sys,time,json,ctypes
from itertools import islice
from hashlib import sha256

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from paired_cuts_control import make,disrupt,read,diagonal,score,fit,isolated,one_side
from scale_train_once import SOURCES,tokens

ARMS=('literal','expand','merge')


def classify_positive(held,seen):
    novel={p for p in held if any(not set(w)<=s for w,s in zip(p,seen))}
    return novel


def tally(held,forecasts,novel,negative,misfit):
    counts={'types':len(held),'new':len(novel&held.keys()),'negative':len(negative)}
    for name,pred in forecasts.items():
        r=score(held,pred)
        r['false']=sum(pred[p][0]==1 for p in negative)
        r['negative_path']=sum(pred[p][0]>0 for p in negative)
        r['negative_ambiguous']=sum(pred[p][0]>1 for p in negative)
        assert r['negative_path']==r['false']+r['negative_ambiguous']
        assert r['total']==len(held)
        assert r['true']==sum(map(len,held.values()))
        counts[name]=r
    for side in (0,1):
        own={p:{c[side] for c in S} for p,S in held.items()}
        for method,reader in misfit[side].items():
            counts[method]=score(own,reader)
    for old,new in [('isolated','oracle'),('learned','oracle'),('learned','isolated')]:
        def correct(p,model):
            return forecasts[model][p]==(1,held[p])
        counts[new+'_over_'+old]=sum(correct(p,new) and not correct(p,old) for p in held)
        counts[new+'_loss_'+old]=sum(not correct(p,new) and correct(p,old) for p in held)
    return counts


def true_path(p,cuts,book):
    i=j=0
    for u,v in sorted(cuts)+[tuple(map(len,p))]:
        if (p[0][i:u],p[1][j:v]) not in book:
            return False
        i,j=u,v
    return True


def gate(v,method):
    r=v[method]
    return [v['types']>=100,5*r['exact']>=4*v['types'],
            r['cuts']>0 and 20*r['hits']>=19*r['cuts'],
            r['true']>0 and 4*r['hits']>=3*r['true'],
            v['negative']>=100,20*r['false']<=v['negative']]


def experiment(train,test,lang,arm,guard):
    F,T,H,D,extended,extras=make(train,test,lang,arm)
    FV=tuple(dict.fromkeys(F))
    seen=tuple(set(z for p in FV for z in p[i]) for i in (0,1))
    novel=classify_positive(H,seen)
    assert novel=={p for p,S in T if p in H and any(not set(w)<=s for w,s in zip(p,seen))}
    altered=disrupt(FV,(lang,arm,'fit'))
    # Right-side mapping is a permutation of distinct right images of the
    # evaluated held types alone. Apply to repeated occurrences consistently.
    noisy=disrupt(H,(lang,arm,'held'))
    pairmap=dict(zip(H,noisy,strict=True))
    fullfit=set(FV)
    changed={q for p,q in pairmap.items() if p!=q}
    assert len(set(noisy))==len(H)
    # Score all endpoints BEFORE defining the invalid negatives by oracle.
    trained,info,_=fit(FV,guard=guard)
    bad,control,_=fit(altered,guard=guard)
    I=isolated(FV)
    J=isolated(altered)
    assert I<=D
    queries=set(H)|changed
    predictions={name:read(queries,book,guard) for name,book in
                 [('isolated',I),('learned',trained),('disrupted',bad),
                  ('disrupted_iso',J),('oracle',D),('extended',extended)]}
    predictions['diagonal']=diagonal(queries,seen)
    for p,S in H.items():
        assert predictions['extended'][p]==(1,S)
        assert predictions['oracle'][p]==((0,frozenset()) if p in novel else (1,S))
    one=[]
    for i in (0,1):
        images={p[i] for p in D}
        one.append({('right' if i else 'left')+label:{p:one_side(p[i],images,g) for p in H}
                    for g,label in ((False,'_fewest'),(True,'_shortest'))})
    invalid={q for q in changed if not predictions['extended'][q][0]}
    assert not invalid & (fullfit|H.keys())
    actual_changed={q for p,q in zip(FV,altered) if p!=q}
    fit_possible=sum(v[0]>0 for v in read(actual_changed,D,guard).values())
    occurrences=[p for p,_ in T if p in H]
    assert len(occurrences)+sum(p in fullfit for p,_ in T)==len(T)
    r=dict(train_tokens=len(F),training=len(FV),test_tokens=len(T),held_tokens=len(occurrences),
           test_types=len({p for p,_ in T}),novel_signs=extras,
           train_changed=len(actual_changed),train_legal=fit_possible,
           train_same_pool=len(actual_changed & fullfit),train_held_collision=len(actual_changed&H.keys()),
           negative_fit_collision=len(changed&fullfit),negative_held_collision=len(changed&H.keys()),
           negative_disrupted_fit_collision=len(invalid&set(altered)),
           negative_changed=len(changed),negative_legal=len(changed-invalid),
           negative_tokens=sum(pairmap[p] in invalid for p in occurrences),
           left_shared=len(H)-len({p[0] for p in H}),right_shared=len(H)-len({p[1] for p in H}),
           oracle_units=len(D),isolates=len(I),learned_true=len(D&trained.keys()),
           learned=info,disrupted=control)
    changed_orig={p for p,q in zip(FV,altered) if p!=q}
    r['training_changed_tokens']=sum(p in changed_orig for p in F)
    for role,U in [('all',H),('multi',{p:S for p,S in H.items() if S})]:
        N={pairmap[p] for p in U if pairmap[p] in invalid}
        counts=tally(U,predictions,novel,N,one)
        counts.update(negative_new=len(classify_positive(N,seen)),
                      changed=sum(p!=pairmap[p] for p in U),
                      negative_repeated=sum(pairmap[p] in N for p in occurrences))
        assert counts['extended']['exact']==len(U)
        assert counts['oracle']['exact']==len(U)-counts['new']
        assert counts['oracle']['false']==counts['extended']['false']==0
        assert counts['isolated']['wrong']==0 and counts['isolated']['false']==0
        for name,book in [('learned',trained),('isolated',I),('disrupted',bad)]:
            a=counts[name]
            supported={p for p,g in U.items() if true_path(p,g,book)}
            assert not supported & novel
            a['supported']=len(supported)
            a['ambiguous_true']=sum(predictions[name][p][0]>1 for p in supported)
            assert a['supported']==a['exact']+a['ambiguous_true']
            assert a['paths']<=len(U)-counts['new']
        for name in ('learned','isolated','oracle','extended','diagonal','disrupted','disrupted_iso'):
            counts[name]['gate']=gate(counts,name)
        r[role]=counts
    return r


def fixture():
    import random
    rng=random.Random(419)
    def words(n):
        return [''.join(rng.choices('abcdefgh',k=rng.randrange(1,7))) for _ in range(n)]
    train=list('abcdefgh')+words(200)
    test=['mna','mna','m','m','a']+words(120)
    for a in ARMS:
        z=experiment(train,test,'fixture',a,lambda:None)
        assert z['all']['new']==2 and z['multi']['new']==1
        assert z['held_tokens']>=z['all']['types']+2
        assert z['all']['isolated']['exact']==z['all']['oracle']['exact']
        assert z['all']['negative']>0
        assert z['negative_changed']==z['all']['negative']+z['negative_legal']
    print('three integrated fixtures passed')


def peak():
    from ctypes import wintypes
    class Usage(ctypes.Structure):
        _fields_=[('cb',wintypes.DWORD),('fault',wintypes.DWORD),('peak',ctypes.c_size_t),
                  ('spare',ctypes.c_size_t*7)]
    u=Usage()
    u.cb=ctypes.sizeof(u)
    handle=ctypes.windll.kernel32.GetCurrentProcess()
    assert ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(handle),ctypes.byref(u),u.cb)
    assert u.peak>0
    return u.peak


def run():
    start=time.monotonic()
    def guard():
        if time.process_time()>=120 or time.monotonic()-start>=240 or peak()>=768*2**20:
            raise TimeoutError
    path=ROOT/'reports'/'PAIRED_CUT_COUNTS.json'
    with path.open('xb') as f:
        stage='preflight'
        try:
            guard()
            import numpy as np
            assert np.__version__=='2.3.2'
            p=ROOT/'src/statistics/lemma_control.py'
            assert sha256(p.read_bytes()).hexdigest()=='80fe591c693637efc486b4ecc2153b39e2aeeeafcc8bab5fdb294cadea1e6d76'
            sys.path.insert(0,str(p.parent))
            import lemma_control as L
            assert Path(L.__file__).resolve()==p
            results={}
            for lang,(folder,length,pin) in SOURCES.items():
                stage=lang+' load'
                src=ROOT/'results'/'preparation'/folder/'train2'/'body.bin'
                assert src.resolve()==src
                raw=src.read_bytes()
                assert len(raw)==length and sha256(raw).hexdigest()==pin
                words=list(islice(tokens(L,raw),11540))
                del raw
                assert len(words)==11540 and max(map(len,words))<=64
                results[lang]={}
                for arm in ARMS:
                    stage=lang+' '+arm
                    guard()
                    z=experiment(words[:8000],words[8000:],lang,arm,guard)
                    results[lang][arm]=z
                    guard()
                    print('verified',stage,flush=True)
                del words
            results['decision']=all(all(results[v][a]['multi']['learned']['gate'])
                                    for v in SOURCES for a in ARMS[1:])
            results['resources']=[time.process_time(),peak()]
            b=json.dumps(results,sort_keys=True,separators=(',',':'),allow_nan=False).encode()+b'\n'
            assert len(b)<2**20
            guard()
            assert f.write(b)==len(b)
            print('verified aggregate',results['resources'])
        except BaseException:
            print('HOLD',stage)
            raise SystemExit(1) from None


if __name__=='__main__':
    if not __debug__ or not sys.flags.isolated or not sys.dont_write_bytecode:
        raise SystemExit(1)
    if sys.argv[1:]==['invented']:
        fixture()
        print('peak',peak())
    elif sys.argv[1:]==['aggregate']:
        run()
    else:
        raise SystemExit(1)
