from itertools import product,permutations

OBJECTIVES=('total_mass','best_path_product')
SEARCH_SETTINGS=((6,64),(1,64),(6,1))

def partials(K=3):
    result=[]
    for p in product((None,*range(K)),repeat=K):
        fixed=[v for v in p if v is not None]
        if len(fixed)==len(set(fixed)):result.append(p)
    assert K!=3 or len(result)==34
    return result

def compatible(p,k):return all(v is None or v==w for v,w in zip(p,k))

def refinement_edges(ps):
    out=[]
    for p in ps:
        used={v for v in p if v is not None}
        for i,v in enumerate(p):
            if v is not None:continue
            for w in range(len(p)):
                if w in used:continue
                q=list(p);q[i]=w;out.append((p,tuple(q)))
    assert len(ps)!=34 or len(out)==63
    return out
