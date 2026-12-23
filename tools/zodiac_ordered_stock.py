"""Pooled E2315 agreed singles only. No address outputs or panel assignments."""
from collections import Counter
from hashlib import sha256, sha1
from itertools import combinations, product
from pathlib import Path
import ctypes, json, sys, time

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'results/preparation/zodiac_ordered_stock'
PIN = '7cf4b27b3e110816d560a9ff16d9c1b7c3944f3690dcaa1be94b908f668c2cda'
T0 = time.monotonic()


def usage():
    import ctypes.wintypes as wt
    class PM(ctypes.Structure):
        _fields_ = [('cb',wt.DWORD),('faults',wt.DWORD),('peak',ctypes.c_size_t),('other',ctypes.c_size_t*7)]
    pm = PM()
    pm.cb = ctypes.sizeof(pm)
    assert ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(-1),
                                                    ctypes.byref(pm),pm.cb) and pm.peak
    return dict(cpu=time.process_time(),elapsed=round(time.monotonic()-T0,3),bytes_peak=pm.peak)


def guard():
    r = usage()
    if r['cpu'] >= 45 or r['elapsed'] >= 90 or r['bytes_peak'] >= 320*2**20:
        raise TimeoutError
    return r


def form(xs):
    ids={}
    return tuple(ids.setdefault(x,len(ids)) for x in xs)


def alt(xs):
    return tuple(len(set(xs[:xs.index(x)])) for x in xs)


def key(xs, reverse):
    return min(form(xs),form(xs[::-1])) if reverse else form(xs)


def paths(word, edges, other=False):
    # Only forget labels impossible on the entire remaining tape. Retain their
    # old numerical classes in the pattern. The backward pass reverses outputs too.
    if other:
        word=word[::-1]
        edges={(s[::-1],u[::-1]) for s,u in edges}
    n=len(word)
    steps=[[(i+len(s),u) for s,u in edges if word.startswith(s,i)] for i in range(n)]
    future=[set() for i in range(n+1)]
    for i in reversed(range(n)):
        future[i]=future[i+1].union(*(set(u) for _,u in steps[i]))
    front=[set() for i in range(n+1)]
    front[0].add(((),()))
    count=1
    for i in range(n):
        while front[i]:
            p,d=front[i].pop()
            for j,u in steps[i]:
                live=dict(d)
                q=list(p)
                for v in u:
                    if v not in live:
                        live[v]=max(q,default=-1)+1
                    q.append(live[v])
                state=(tuple(q),tuple(sorted((v,k) for v,k in live.items() if v in future[j])))
                if state not in front[j]:
                    front[j].add(state)
                    count+=1
                    if count%1024==0:guard()
                    if count>120000:raise TimeoutError
    if other:return frozenset(alt(p[::-1]) for p,d in front[n])
    return frozenset(p for p,d in front[n])


def direct(word, edges):
    if not word:yield ();return
    for s,u in edges:
        if word.startswith(s):
            for rest in direct(word[len(s):],edges):
                yield u+rest


def charts():
    for path,blob in [('tools/reader_vote_address.py','27bab6e2939e7ccb7198068c85be2319e16fbe77'),
                      ('tools/zodiac_profile_sensitivity.py','1f79ea991d486b386b4663220feb49625ff9b153'),
                      ('src/corpus/atomic_units.py','32cd8d4aa5135d44d8f7b793804496e9b2d72246')]:
        b=(ROOT/path).read_bytes()
        assert sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==blob
    for suffix,h in [('Eva','7f37853510144fb3e2dc3ee9458d634f41e6d95bc1fbf1c4b8f479a53a021f81'),
                     ('EvaT','c8ff6e19b0273ceaa2f5a8a82584dc3bc9eec08f004864836988969601f9c96c')]:
        assert sha256((ROOT/f'data/raw/E008_sources/STA-{suffix}_def.bit').read_bytes()).hexdigest()==h
    sys.path.insert(0,str(ROOT))
    from tools.zodiac_profile_sensitivity import STA, FSG, CROSS
    def named(table,name):
        return {(s,tuple((name,c) for c in units)) for units,s in table}
    v=named(CROSS.items(),'V')
    f=named(FSG,'F')
    sta={(r.spelling,(('S',r.code),)) for t in STA.values() for r in t.rules}
    return v,f,v|f|sta|named([('D','j')],'F'),STA


def convert(word, mix, charts):
    if not word or not word.isascii() or not word.isalpha() or not word.islower():return frozenset()
    v,f,edges,tables=charts
    if not mix:
        p=paths(word,v)
        assert p==frozenset(alt(x) for x in direct(word,v))
        return p
    # Literal fallback cannot cure an unavailable scoped chart under the old rule.
    if not paths(word,v) or not paths(word,f):return frozenset()
    try: a,b=[t.encode(word)[0] for t in tables.values()]
    except ValueError:return frozenset()
    if a!=b:return frozenset()
    e=edges | {(c,(('E',c),)) for c in word}
    p=paths(word,e)
    assert p==paths(word,e,True)
    return p


def project(mix, tables):
    raw=(ROOT/'results/E2315/producer_AGREE.json').read_bytes()
    assert sha256(raw).hexdigest()==PIN
    prior=json.loads(raw)
    overall=prior['all_eight']['measurements']['single']['1']
    assert (overall['observed'],overall['required_entries'])==(92,88)
    # Page totals only, no stocks keyed by address. Retain only a scalar
    # lower bound on the highest covered count inside each pool.
    from tools.zodiac_profile_sensitivity import page_bounds
    low=page_bounds(prior,'single')
    assert max(low.values())<=22
    pools=[]
    for pool in prior.values():
        g=len(pool['pages'])
        assert 2<=g<=8
        for q in pool['measurements']['single'].values():
            t=max((q['observed']-q['exceptions']+g-1)//g,
                  max(low[p]-e for p,e in zip(pool['pages'],q['per_page'],strict=True)))
            assert 0<=t<=22
            poolitems=[]
            for w,n in q['optimal_inventory'].items():
                assert n>=1
                guard()
                poolitems.append((convert(w,mix,tables),n))
            pools.append((g,t,poolitems))
    return pools


def demand(S, pools):
    out=0
    for g,t,items in pools:
        forced=[n for r,n in items if r and r<=S]
        total=sum(forced)
        out=max(out,(total+g-1)//g,max(forced,default=0),t+total-sum(n for r,n in items))
    return out


def capacities(pools,reverse):
    # Use anonymous sets. Preserve separate multiplicities for distinct stock
    # spellings even if their options coincide. No inventory intersection.
    rows=[(g,t,[(frozenset(key(p,reverse) for p in opts),n) for opts,n in items])
          for g,t,items in pools]
    sets=sorted({s for g,t,items in rows for s,n in items if s},key=lambda s:sorted(s))
    universe=sorted(set().union(*sets))
    if len(universe)>30000:raise TimeoutError
    # One representative per identical incidence column. Any demand for a set
    # that cuts a column can only weaken when we count just its whole columns.
    cols={}
    for p in universe:
        sig=tuple(i for i,s in enumerate(sets) if p in s)
        cols.setdefault(sig,[]).append(p)
    idx={p:j for j,pp in enumerate(cols.values()) for p in pp}
    small={s:frozenset(idx[p] for p in s) for s in sets}
    small[frozenset()]=frozenset()
    stock=[(g,t,[(small[s],n) for s,n in items]) for g,t,items in rows]
    classes=sorted(set(small.values())-{frozenset()},key=lambda x:tuple(sorted(x)))
    U=frozenset(idx.values())
    groups=set(classes)|{U}|{frozenset([p]) for p in U}
    groups.update(a|b for a,b in combinations(classes,2))
    for feat in (len,lambda p:tuple(sorted(Counter(p).values()))):
        by={}
        for p in universe:by.setdefault(feat(p),set()).add(idx[p])
        groups.update(frozenset(s) for s in by.values())
    groups.discard(frozenset())
    bounds={}
    for S in groups:
        d=demand(S,stock)
        if d:bounds[S]=d
    guard()
    # Generate a feasible allocation, adding any violated subset from matching.
    allocation,rounds=cover(stock,bounds)
    proof=packing(bounds)
    used=set()
    for S in proof:
        raw={p for p,i in idx.items() if i in S}
        assert raw.isdisjoint(used) and raw
        used.update(raw)
        # Independent certificate arithmetic on the uncompressed sets.
        best=0
        for g,t,items in rows:
            count=0;outside=0
            for s,n in items:
                if s and not s-raw:count+=n;best=max(n,best)
                else:outside+=n
            best=max(best,-(-count//g),t-outside)
        assert best==bounds[S]
    lower=sum(bounds[s] for s in proof)
    top=sum(allocation.values())
    assert lower<=top
    # Independent all-subset check via capacitated network flows.
    check_cap(stock,allocation)
    assert all(sum(allocation[i] for i in s)>=k for s,k in bounds.items())
    return dict(reversal=reverse,pooled_floor=lower,cover=top,
                physical_interval=[max(30,lower),88],relaxation_interval=[max(30,lower),max(30,top)],
                contributions=sorted(bounds[s] for s in proof),
                pooled_constraints=len(bounds),cut_rounds=rounds,pattern_count=len(universe),
                incidence_classes=len(U),wildcard_copies_over_all_stocks=sum(n for g,t,x in rows for s,n in x if not s),
                nonempty_options=len(sets))


def packing(bounds):
    single={s for s in bounds if len(s)==1}
    score=lambda a:sum(bounds[s] for s in a)
    best=single
    for pr in (lambda s:(-bounds[s],len(s)),lambda s:(len(s),-bounds[s]),
               lambda s:(-bounds[s]/len(s),len(s))):
        got=set();used=set()
        for s in sorted(bounds,key=lambda s:(pr(s),sorted(s))):
            if used&s or bounds[s]<sum(bounds.get(frozenset([i]),0) for i in s):continue
            used.update(s);got.add(s)
        got.update(x for x in single if not used&x)
        if score(got)>score(best):best=got
    return best


def deficient(stock,cap):
    cuts=set()
    for g,t,items in stock:
        seq=[s for s,n in items if s for _ in range(n)]
        for mult,goal in [(g,len(seq)),(1,t-sum(n for s,n in items if not s))]:
            if goal<=0:continue
            taken={}
            def augment(i,seen):
                for c in sorted(seq[i]):
                    for j in range(mult*cap[c]):
                        v=c,j
                        if v in seen:continue
                        seen.add(v)
                        if v not in taken or augment(taken[v],seen):
                            taken[v]=i
                            return True
                return False
            for i in range(len(seq)):
                augment(i,set())
                if len(taken)>=goal:break
            if len(taken)<goal:
                left=set(range(len(seq)))-set(taken.values())
                while True:
                    right=frozenset().union(*(seq[i] for i in left))
                    add={i for (c,_),i in taken.items() if c in right}
                    if add<=left:break
                    left.update(add)
                assert demand(right,stock)>sum(cap[i] for i in right)
                cuts.add(right)
    return cuts


def cover(stock,bounds):
    cap=Counter()
    for it in range(1,100):
        guard()
        while True:
            req=[s for s,v in bounds.items() if sum(cap[i] for i in s)<v]
            if not req:break
            hits=Counter(i for s in req for i in s)
            smallest=min(map(len,req))
            tight=Counter(i for s in req if len(s)==smallest for i in s)
            cap[max(tight,key=lambda i:(tight[i],hits[i],-i))]+=1
        bad=deficient(stock,cap)
        if not bad:
            for i in sorted(cap):
                while cap[i]:
                    cap[i]-=1
                    if any(sum(cap[j] for j in s)<v for s,v in bounds.items()) or deficient(stock,cap):
                        cap[i]+=1;break
            return cap,it
        for s in bad:bounds[s]=demand(s,stock)
    raise TimeoutError


def check_cap(stock,cap):
    # Residual network BFS on spelling vertices with integer demands.
    for g,t,items in stock:
        required=t
        for s,n in items:
            if not s:required-=n
            else:assert sum(cap[i] for i in s)>=n
        for scale,goal in ((1,required),(g,sum(n for s,n in items if s))):
            graph={}
            def edge(a,b,w):
                graph.setdefault(a,{})[b]=w
                graph.setdefault(b,{})[a]=0
            for i,(s,n) in enumerate(items):
                if s:
                    edge('in',i,n)
                    for k in s:edge(i,('p',k),n)
            for k,n in cap.items():edge(('p',k),'out',n*scale)
            for _ in range(goal):
                queue=['in'];via={'in':None}
                for a in queue:
                    for b,n in graph[a].items():
                        if n>0 and b not in via:
                            via[b]=a;queue.append(b)
                    if 'out' in via:break
                assert 'out' in via
                b='out'
                while b!='in':
                    a=via[b];graph[a][b]-=1;graph[b][a]+=1;b=a


def tests():
    tables=charts()
    assert convert('iin',False,tables) and convert('iin',True,tables)
    assert not convert('?',False,tables)
    edges={('a',(1,)),('aa',(2,)),('ab',(1,3)),('b',(3,)),('b',(4,))}
    for n in range(1,7):
        for w in product('ab',repeat=n):
            w=''.join(w)
            a={form(x) for x in direct(w,edges)}
            assert a==paths(w,edges)==paths(w,edges,True)
            assert {min(alt(x),alt(x[::-1])) for x in direct(w,edges)}=={key(x,True) for x in a}
    assert not paths('q',edges)
    assert key((4,4,2),True)==key((0,3,3),True)!=key((4,2,4),True)
    assert key((4,4,2),False)!=key((0,3,3),False)
    # Two slots per panel. Wildcard permits every pattern in this tiny universe.
    a,b,c=(0,0,1),(0,1,0),(0,1,1)
    opts=[frozenset(s) for s in [(a,),(b,),(c,),(a,b),()]]
    count=0
    for ps in product(combinations(opts,2),repeat=2):
        for rev in [False,True]:
            stock=[(1,2,[(s,1) for s in p]) for p in ps]
            z=capacities(stock,rev)
            oracle=min((Counter(u[:2])|Counter(u[2:])).total() for u in
                       (list(map(lambda v:key(v,rev),r)) for r in product(*(s or {a,b,c} for s in sum(ps,())))))
            assert z['pooled_floor']<=oracle
            count+=1
    # Duplicated entries, private alphabets, direction changes and omissions.
    bank=[(i%5,i//5,(i*2)%7,i%5) for i in range(29)]
    bank.append(bank[0])
    panels=[]
    for j in range(8):
        local=Counter()
        for i,word in enumerate(bank):
            if (i+j)%7==0:continue
            obs=tuple((k+j)%8 for k in word)
            if (i+j)%2:obs=obs[::-1]
            assert key(obs,True)==key(word,True)
            local[frozenset((form(obs),form(obs+(obs[0],))))]+=1
        panels.append(local)
    combined=Counter()
    for p in panels:combined|=p
    r=capacities([(8,max(map(Counter.total,panels)),list(combined.items()))],True)
    assert r['pooled_floor']<=30
    for rev in (False,True):
        assert capacities([(2,2,[(frozenset([a]),2)])],rev)['pooled_floor']==2
    print('passed',count,'tiny lists, 126 segmentation fixtures, 8 private alphabets',guard())


def run(mix):
    import os,threading
    def monitor():
        while True:
            time.sleep(.05)
            try: guard()
            except Exception:os._exit(73)
    BASE.mkdir(parents=True,exist_ok=True)
    with (BASE/('mixed.json' if mix else 'inverse.json')).open('xb') as f:
        threading.Thread(target=monitor,daemon=True).start()
        try:
            data=project(mix,charts())
            rows=[capacities(data,v) for v in (True,False)]
            assert rows[0]['pattern_count']<=rows[1]['pattern_count']
            result=dict(checked=rows,resources=guard())
        except Exception as ex:
            result=dict(unresolved=True,category=type(ex).__name__,resources=usage())
        b=json.dumps(result,sort_keys=True,indent=1).encode()+b'\n'
        assert len(b)<16384
        f.write(b)
        print(result)
        if 'unresolved' in result:raise SystemExit(1)


if __name__=='__main__':
    assert sys.flags.isolated and sys.dont_write_bytecode and __debug__ and Path.cwd()==ROOT
    {'tests':tests,'inverse':lambda:run(False),'mixed':lambda:run(True)}[sys.argv[1]]()
