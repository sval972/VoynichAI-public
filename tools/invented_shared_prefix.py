"""Artificial parity only, no files. Two bits in each marginal."""
from itertools import combinations
from time import process_time


def span(vectors):
    H={0}
    for v in vectors:
        H|={v^x for x in H}
    return frozenset(H)


def basis(V):
    out=[]
    seen={0}
    for x in sorted(V):
        if x not in seen:
            out.append(x)
            seen|={x^y for y in seen}
    return out


def project(z,left):
    return z&3 if left else z&12


def parameters(V):
    return tuple(len(basis({project(x,s) for x in V})) for s in (True,False))+(len(basis(V)),)


def construction(U,K,d,left):
    """Return common pieces and prefix menu in latent coefficient coordinates."""
    L=basis({x for x in U if project(x,True)==x})
    R=basis({x for x in U if project(x,False)==x})
    joined=L+R
    link=[]
    for x in sorted(U):
        if x not in span(joined+link):
            link.append(x)
    q=min(len(L),len(R))
    pieces=link+[l^r for l,r in zip(L,R)]+L[q:]+R[q:]
    extra=[x^y for x,y in zip(L,R)]
    assert all(x in pieces for x in extra)
    # Insert pure projected generators from the side with the extra prefix.
    pure=(L if left else R)[:q]
    b=min(len(pure),K-len(pieces))
    assert b>=0 and len(pure)-b<=d
    return pieces+pure[:b],[pieces.index(x) for x in extra[b:]]


def check_witness(U,K,d,left):
    pieces,axes=construction(U,K,d,left)
    assert len(pieces)<=K and len(axes)<=d
    H=span(pieces)
    assert len(H)==2**len(pieces)
    assert H<=U and len(H)==2**min(K,len(basis(U)))
    for side in (True,False):
        assert {project(x,side) for x in H}=={project(x,side) for x in U}
    prefix=span([project(pieces[i],left) for i in axes])
    assert U=={x^y for x in H for y in prefix}


def exhaustive(left):
    # Independent reachability: arbitrary sets of distinct nonzero unit
    # outputs and every subset of <=2 prefix directions from their uses.
    found=set()
    ops=0
    for k in range(5):
        for book in combinations(range(1,16),k):
            H={0}
            for piece in book:
                H=H.union(tuple(x^piece for x in H))
            # Prefix contributions come from exactly these same units.
            outputs=sorted({project(x,left) for x in H}-{0})
            for d in range(3):
                for axes in combinations(outputs,d):
                    reachable=set(H)
                    for y in axes:
                        reachable.update([x^y for x in reachable])
                    found.add((k,d,frozenset(reachable)))
                    ops+=1
    return found,ops


def menu_min(rows,k,left):
    # All books at exactly the given small positive budget, all menus and offsets.
    for m in range(1,5):
        for book in combinations(range(1,16),k):
            H=span(book)
            menu={project(x,left) for x in H}
            for choices in combinations(menu,m):
                V={h^p for h in H for p in choices}
                if any(rows<={off^x for x in V} for off in range(16)):
                    return m


def marginal_corollary():
    # Only the published scalar packet sums. Common column at each sampled K
    # was attained by the pooled partition itself (SHARED_PARITY_COROLLARY).
    # Prior figures are upper bounds on the PARTICULAR partition's exact
    # arithmetic, not upper bounds on actual conversion errors.
    import json
    from pathlib import Path
    data=json.loads((Path(__file__).resolve().parents[1]/'reports'/'SHARED_PARITY_COUNTS.json').read_bytes())
    direct={'IT':[(457,326),(270,182),(153,44)],'ZL':[(170,105),(104,55),(62,0)]}
    for view in ('IT','ZL'):
        for j in (0,1):
            rows=[]
            for p,D in zip(('ALL','EQUAL','UNEQUAL'),direct[view]):
                v=data[view+'_EVA '+p][3]
                assert all(row[0]==row[-1] for row in v)
                rows.append([max(0,row[j]-D[j]) for row in v])
            print(view,('common','local')[j],rows,
                  [max(a,b+c) for a,b,c in zip(*rows)])
    for r in range(1,15):
        for x in range(1,r+1):
            for k in range(15):
                assert max(0,r-1-k)-(r-x)<=max(0,x-1-k)


def run():
    assert __debug__
    start=process_time()
    clouds={}
    for mask in range(1,65536):
        rows={x for x in range(16) if (1<<x)&mask}
        a=min(rows)
        U=span([x^a for x in rows])
        clouds[U]=clouds.get(U,0)+1
    assert len(clouds)==67 and sum(clouds.values())==65535
    checked=positive=ops=0
    for left in (True,False):
        reached,n=exhaustive(left)
        ops+=n
        for U in clouds:
            A,B,R=parameters(U)
            for k in range(5):
                for d in range(3):
                    exact=any(i<=k and j<=d and U<=H for i,j,H in reached)
                    assert exact==(k>=max(A,B) and k+d>=R)
                    if exact:
                        check_witness(U,k,d,left)
                    checked+=1
                    positive+=int(exact)
    for left in (True,False):
        assert menu_min({0,1,2,4,8},2,left)==3
        assert menu_min(set(range(16)),2,left)==4
    # Zero parity can be nonempty. A completely erased projection is allowed.
    for x in range(16):
        assert x^x==0
        for z in range(16):
            assert x^project(z,False)==(x^z)^project(z,True)
    assert parameters(span([1,2]))==(2,0,2)
    # All three right strings have the same parity but two independent
    # integer count differences; a one-unit unchanged side cannot produce them.
    counts=[(w.count('a'),w.count('b')) for w in ('a','aaa','abb')]
    assert {(a%2,b%2) for a,b in counts}=={(1,0)}
    assert counts[1]==(3,0) and counts[2]==(1,2)
    assert process_time()-start<15
    print('clouds',sum(clouds.values()),'spans',len(clouds),'cases',checked,
          'positive',positive,'direct configurations',ops,'CPU',round(process_time()-start,3))


if __name__=='__main__':
    import sys
    if sys.argv[1:]==['totals']:
        marginal_corollary()
    else:
        assert sys.argv[1:]==[]
        run()
