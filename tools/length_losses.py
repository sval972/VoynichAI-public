"""Stage Q. Check overlaps, losses and gathering units on saved masked inventory only."""
import sys,itertools,hashlib
from functools import lru_cache
from pathlib import Path
from collections import Counter,defaultdict
sys.path.insert(0,str(Path(__file__).resolve().parent))
import length_stock as f
from length_audit import enum
def disjoint(edges):
    # Each offer consumes one or two whole gatherings. Equal masks collapse.
    types={frozenset(e) for e in edges}
    units=frozenset().union(*types)
    @lru_cache(None)
    def dp(left):
        if not left:return 0
        k=min(left)
        return max([dp(left-{k})]+[1+dp(left-e) for e in types if k in e and e<=left])
    n=dp(units)
    # A one-gathering offer can always replace a two-gathering one using it.
    one={min(e) for e in types if len(e)==1}
    assert n==len(one)+f.packing(sorted(tuple(sorted(e)) for e in types if e.isdisjoint(one)))['size']
    return n
def test():
    choices=[(a,b) for a in range(3) for b in range(a,3)]
    for mask in range(64):
        E=[set(x) for i,x in enumerate(choices) if mask>>i&1]
        assert disjoint(E)==max(n for n in range(len(E)+1) for z in itertools.combinations(E,n) if len(set().union(*z))==sum(map(len,z)))
def compute():
    assert f.bind()==f.read('pins')
    F=f.read('frame');O=f.read('counts')
    Y={};Q={};R={}
    for w,n in zip(f.W,[2978,2979]):
        a=F[w]['first'];patterns=F[w]['patterns']
        assert Counter(a['train'])+Counter(a['validation'])==Counter(a['all'])==Counter(a['out20'])+Counter(a['q20'])
        assert sum(patterns.values())==sum(a['all'].values())==n
        assert Counter({k:sum(v for i,v in patterns.items() if i.split('+')[0]==k) for k in a['all']})==a['all']
        Y[w]=dict(rows=n,only_failure={k:v for k,v in patterns.items() if k!='ok' and '+' not in k})
        R[w]=F[w]['rows']
        assert set(R[w]) and all(set(x)=={'split','stratum','h','m','classes'} for x in R[w].values())
        for k in ('all','out20'):
            rows={a:r for a,r in R[w].items() if k=='all' or not r['h'].startswith('q20-')}
            E,_=enum(rows);Q[w,k]=set(E)
            units=Counter(x for pair in E for x in pair)
            degrees=defaultdict(list)
            for name,c in units:degrees[name].append(c)
            qq=[{rows[a]['h'].split('-')[0] for a,c in e} for e in E]
            z=O[w][k]
            assert (len(E),len(units),len(degrees))==(z['pairs'],z['incidence']['site']['distinct'],z['incidence']['row']['distinct'])
            assert sum(deg>1 for deg in units.values())==z['incidence']['site']['repeat']
            assert sum(len(e)==2 for e in qq)==z['cross_gathering']
            assert disjoint(e for e in qq if len(e)==2)==z['cert']['gathering']['size']
            Y[w][k]=dict(share_one_or_more_sites=sum(z*(z-1)//2 for z in units.values()),
                overlapping_site_pairs=sum(0<abs(c-b)<8 for t in degrees.values() for c,b in itertools.combinations(t,2)),
                gathering_without_reuse_between_pairs=disjoint(qq),same_gathering=sum(len(t)==1 for t in qq))
    for k in ('all','out20'):
        A,B=[Q[w,k] for w in f.W]
        z=O['common_'+k]
        assert len(A&B)==z['oriented']
        assert len({frozenset(t) for t in A}&{frozenset(t) for t in B})==z['unordered']
        def widths(w):return {(a,c,r['m']) for a,r in R[w].items() if k=='all' or not r['h'].startswith('q20-') for c in range(4,r['m']-3)}
        S,T=map(widths,f.W)
        both={(a,c) for a,c,m in S&T}
        assert len({(a,c) for a,c,m in S}&{(a,c) for a,c,m in T})==z['centers']
        assert sum(x in both and y in both for x,y in A&B)==z['both_widths']
        Y[k]=dict(common_sites_plus_width=len(both),common_pair_sites=len(set(itertools.chain.from_iterable(A&B))))
    return dict(checks=Y,sha256={k:hashlib.sha256((f.D/(k+'.json')).read_bytes()).hexdigest() for k in ('frame','counts','pins')})
if __name__=='__main__':
    f.safe();test();x=compute()
    if sys.argv[1:]==['write']:f.put('audit',x)
    else:assert sys.argv[1:]==['check'] and f.read('audit')==x
    print(x)
