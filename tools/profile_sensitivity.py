"""Model restrictions and exact sensitivity. No measured response."""
from profile_design import *
def restrictions(ps):
    # Dependencies are the null space of the transpose, on profile rows.
    X=[code(p) for p in ps]
    basis=Span(zip(*X),len(ps))
    free=set(range(len(ps)))-{j for j,v,w in basis.piv}
    out=[]
    for i in sorted(free):
        d=[F(0)]*len(ps)
        d[i]=F(1)
        for j,v,w in reversed(basis.piv):d[j]=-dot(v,d)
        assert all(dot(z,d)==0 for z in zip(*X))
        out.append(tuple(d))
    assert integer_rank(out)==len(out)==len(ps)-integer_rank(X)
    return out

def records(v):return {i:str(x) for i,x in enumerate(v) if x}
def sensitivity(ps):
    X=[code(p) for p in ps]
    A=Span(X,len(cols()))
    J=restrictions(ps)
    B=Span(zip(*X),len(X))
    answers={}
    assert len(J)<=1 # ten-cell application; no generalization to higher nullity
    for key,c in C.items():
        ok,w=A.certificate(c)
        if not ok:
            answers[key]={'alias':records(w)}
            continue
        candidates={w}
        if J:
            u,=J
            for i,z in enumerate(u):
                if z:candidates.add(tuple(subtract(w,u,w[i]/z)))
        size=lambda v:sum(t!=0 for t in v)
        cost=lambda v:sum(map(abs,v))
        v=min(candidates,key=lambda v:(cost(v),size(v),v))
        sparse=min(candidates,key=lambda v:(size(v),cost(v),v))
        # Independent check by all independent row bases. Any independent support extends to one.
        sizes=[]
        for inds in combinations(range(len(ps)),len(A.piv)):
            M=[X[i] for i in inds]
            if integer_rank(M)<len(inds):continue
            possible,coef=Span(M,A.n).certificate(c)
            assert possible
            sizes.append((size(coef),cost(coef)))
        assert min(sizes)==(size(sparse),cost(sparse))
        assert min(b for a,b in sizes)==cost(v)
        signs=[F((z>0)-(z<0)) for z in v]
        if J:
            norm=sum(abs(z) for z,y in zip(u,v) if not y)
            if norm:
                adjust=-dot(u,signs)/norm
                for i,z in enumerate(u):
                    if not v[i]:signs[i]=adjust*((z>0)-(z<0))
        valid,dual=B.certificate(signs)
        assert valid and all(abs(dot(a,dual))<=1 for a in X)
        assert dot(c,dual)==cost(v)
        assert all(dot(z,v)==t for t,z in zip(c,zip(*X)))
        # Exact bounded rates around one half at a one-point perturbation.
        assert dot(v,[F(1,2)+s/100 for s in signs])==cost(v)/100
        answers[key]=dict(l1=str(cost(v)),primal=records(v),dual=records(dual),terms=size(v),
                          sparse=records(sparse),min_terms=size(sparse),sparse_l1=str(cost(sparse)))
    return dict(identities=[records(u) for u in J],sensitivity=answers)
