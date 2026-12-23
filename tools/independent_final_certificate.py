"""Independent maximal compatibility-clique certificate for E084 verification."""
def maximum_compatible(eligible,forbidden,cap=5000000):
    vertices=set(eligible);adj={i:vertices-{i}-{j for j in vertices if tuple(sorted((i,j))) in forbidden} for i in vertices};best=-1;first=None;count=0;states=0
    def visit(chosen,p,x):
        nonlocal best,first,count,states
        states+=1
        if states>cap:raise RuntimeError('Independent verification state cap')
        if not p and not x:
            k=len(chosen);s=sorted(chosen)
            if k>best:best=k;first=s;count=1
            elif k==best:count+=1;first=min(first,s)
            return
        if len(chosen)+len(p)<best:return
        pivot=min(p|x,key=lambda v:(-len(p&adj[v]),v))
        for v in sorted(p-adj[pivot]):
            visit(chosen|{v},p&adj[v],x&adj[v]);p.remove(v);x.add(v)
    visit(set(),vertices,set())
    return dict(alpha=best,first_maximum=first,maximum_count=count,states=states)
