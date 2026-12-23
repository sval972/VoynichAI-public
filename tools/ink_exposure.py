import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ink_stock import *
"""Endpoint capacity under missing catalogue labels. No source except the guarded opportunity table."""
from ink_packs import graph,solve,verify

def loss(pairs,n):
    # Six labels can remove at most the sum of their live incidence counts.
    pages=sorted(set(itertools.chain.from_iterable(pairs)))
    B={a:0 for a in pages}
    for j,e in enumerate(pairs):
        for a in e:B[a]|=1<<j
    best=0
    def visit(left,covered,k):
        nonlocal best
        total=covered.bit_count();best=max(best,total)
        if not k:return
        v=sorted((-(B[x]&~covered).bit_count(),x) for x in left)
        for i,(c,x) in enumerate(v):
            if total-sum(p for p,_ in v[i:i+k])<=best:break
            visit([z for _,z in v[i+1:]],covered|B[x],k-1)
    visit(pages,0,n)
    return best

def test():
    import random
    r=random.Random(41)
    for t in range(5,10):
        P=[tuple(r.sample(range(t),2)) for i in range(100)]
        for k in range(5):
            assert loss(P,k)==max(sum(bool(set(x)&set(e)) for e in P) for x in itertools.combinations(range(t),k))

def study():
    Z=get('ledger');assert Z==build()
    R=Z['lines'];S=Z['sites'];P=Z['pairs']
    def row(i):return R[S[i]['line']]
    simple={a:r for a,r in R.items() if r['simple']}
    A={i for i in S if S[i]['line'] in simple}
    M={k:e for k,e in P.items() if set(e)<=A}
    B={i for e in M.values() for i in e}
    faces={t['page'] for t in simple.values()}
    pairs=[tuple(row(i)['page'] for i in e) for e in M.values()]
    assert all(a!=b for a,b in pairs)
    missing=6
    def interval(K):
        c=Counter(K)
        return [sum(c.values())-sum(sorted(c.values(),reverse=True)[:missing]),sum(c.values())]
    U={k:e for k,e in graph(Z,'sheet').items() if k in M}
    proof=[solve(U,j) for j in (False,True)]
    for j,z in enumerate(proof):verify(U,z,j)
    coverage={i:('label_unknown' if i in A else 'composite_or_panel') for i in S}
    return dict(summary=dict(plain_faces=len(faces),line_reference=interval(r['page'] for r in simple.values()),
      site_reference=interval(row(i)['page'] for i in A),joint_plain_sites=len(B),two_reference=[len(M)-loss(pairs,missing),len(M)],
      sheet_disjoint=[[max(0,len(m)-missing),len(m)] for m,c in proof],
      split=Counter('/'.join(sorted(row(i)['split'] for i in e)) for e in P.values()),
      plain=Counter(sum(i in A for i in e) for e in P.values())),status=coverage,proof=proof)
if __name__=='__main__':
    safe();test();v=study();print(v['summary'])
    if sys.argv[1:]==['write']:save('exposure',v)
    else:assert sys.argv[1:]==['check']
    assert get('exposure')==json.loads(encode(v))
