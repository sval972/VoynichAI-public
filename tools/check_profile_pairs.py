"""Brute checks on synthetic panels only. Published check uses cell totals."""
from collections import Counter
from functools import lru_cache
from itertools import combinations, product
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import profile_pairs as pp
import profile_coverage as pc


def brute(edges):
    @lru_cache(None)
    def solve(nodes):
        if not nodes:
            return 0
        v=min(nodes)
        rest=nodes-{v}
        return max([solve(rest)]+[1+solve(rest-{k}) for k in rest if (v,k) in edges])
    return solve(frozenset(x for e in edges for x in e))


def toy(members):
    # This routine alone constructs fake members. No published input here.
    bank={s:{} for s in pc.SCOPES}
    for split,k,p in members:
        for s in ('all',split):
            bank[s].setdefault(k,Counter())[p]+=1
    for scope,between in product(pp.SCOPES,(False,True)):
        def eligible(i,j):
            a,u,_=members[i]
            b,v,_=members[j]
            ok={'all':True,'train':a==b=='train','validation':a==b=='validation',
                'cross':a!=b}[scope]
            return ok and u.split('-')[0]==v.split('-')[0] and ((u!=v)==between)
        edges={(i,j) for i,j in combinations(range(len(members)),2) if eligible(i,j)}
        got=pp.pairs(bank,scope,between)
        assert got['pairs']==len(edges)
        assert got['partners']==len({n for e in edges for n in e})
        assert got['disjoint']==brute(edges)
        for f in pp.FIELDS:
            differences=Counter()
            eligible_counts=Counter()
            for i,j in edges:
                _,k,p=members[i]
                q=members[j][2]
                key=k.split('-')[0] if between else k
                eligible_counts[key]+=1
                if p!=q and (f=='profile' or p['HLI'.index(f)]!=q['HLI'.index(f)]):
                    differences[key]+=1
            assert got['usable']==len(eligible_counts)
            assert got[f]['pairs']==sum(differences.values())
            assert got[f]['mixed_units']==len(differences)
            expected=sum(F(differences[k],n) for k,n in eligible_counts.items())
            assert got[f]['equal_unit']==(str(expected/len(eligible_counts)) if edges else None)
    # Two artificial naming schemes leave the summaries unchanged.
    alt={s:{k.upper():v for k,v in reversed(list(b.items()))} for s,b in bank.items()}
    assert pp.inventory(bank)==pp.inventory(alt)


def tests():
    train,val='train','validation'
    cells=[(train,'oak-red','1AH'),(val,'oak-red','1AP'),(train,'oak-blue','2BB'),
           (val,'oak-blue','3BS'),(val,'oak-green','2BH')]
    for counts in product(range(3),repeat=len(cells)):
        toy([r for r,n in zip(cells,counts) for _ in range(n)])
    toy([cells[0]]*5+[cells[1],cells[-1],(train,'ivy-amber','1AH')])
    toy([(train,'oak-red','1AH')]*2+[(train,'oak-green','2BH')]*3)
    # Different hypothetical grouping of three repeated labels.
    versions=[[(train,'ash-group','1AH') for n in chunks for _ in range(n)]
              for chunks in ((3,),(2,1),(1,1,1))]
    assert versions[0]==versions[1]==versions[2]
    print('243 artificial split allocations and uneven, nested, repeated cases passed')


def verify():
    # Count pairs as total minus label matches in each block, no member lists.
    raw=pc.pinned()
    stats=pp.inventory(pp.read())
    for scope in pc.SCOPES:
        blocks=pc.contributions(pc.project(pc.json.loads(raw[scope])))
        for f in (*pp.FIELDS,'any'):
            sums=[]
            for level in pc.LEVELS:
                n=0
                for c in blocks[level].values():
                    labels=Counter()
                    for p,y in c.items():
                        if f!='any':
                            labels[p if f=='profile' else p['HLI'.index(f)]]+=y
                    n+=(c.total()**2-c.total()-sum(z*z-z for z in labels.values()))//2
                sums.append(n)
            def get(kind):
                c=stats[kind][scope]
                return c['pairs'] if f=='any' else c[f]['pairs']
            assert sums==[get('within'), get('within')+get('between')]
    print('independent factor complements agree')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('requires checks enabled')
    tests()
    if sys.argv[1:]==['published']:
        verify()
