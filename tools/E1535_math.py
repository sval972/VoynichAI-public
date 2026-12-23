"""Orientation-invariant endpoint-cycle selection and exact block-flip law."""
from collections import Counter,defaultdict,deque
from fractions import Fraction as F
from itertools import product
from math import prod


def path(forest,start,end,audit):
    if audit:
        pending=[(start,[])];seen=set()
        while pending:
            node,edges=pending.pop()
            if node==end:return edges
            if node in seen:continue
            seen.add(node)
            pending.extend((v,edges+[i]) for i,v in sorted(forest.get(node,[]),reverse=True) if v not in seen)
        return None
    q=deque([start]);parents={start:None}
    while q:
        node=q.popleft()
        if node==end:
            answer=[]
            while parents[node] is not None:node,i=parents[node];answer.append(i)
            return answer
        for i,v in sorted(forest.get(node,[])):
            if v not in parents:parents[v]=(node,i);q.append(v)
    return None


def cycles(edges,audit):
    remaining={i:(a,b) for i,a,b in edges if a!=b};assert len(remaining)==sum(a!=b for _,a,b in edges);answer=[]
    while remaining:
        forest=defaultdict(list);root={}
        def find(x):
            root.setdefault(x,x)
            while root[x]!=x:root[x]=root[root[x]];x=root[x]
            return x
        chosen=None
        for i,(a,b) in sorted(remaining.items()):
            connected=path(forest,a,b,True) if audit else path(forest,a,b,False) if find(a)==find(b) else None
            if connected is not None:chosen=sorted(connected+[i]);break
            forest[a].append((i,b));forest[b].append((i,a))
            if not audit:root[find(a)]=find(b)
        if chosen is None:break
        assert len(chosen)>=2 and len(chosen)==len(set(chosen));answer.append(chosen)
        for i in chosen:del remaining[i]
    return answer,sorted(remaining)


def balanced(ids,edges):
    return Counter(edges[i][0] for i in ids)==Counter(edges[i][1] for i in ids)


def current(states,flags,audit):
    if audit:
        y=[int(bool(flags[i]&2)) for i in states];q=[int(bool(flags[i]&1)) for i in states]
        return sum(a*b for a,b in zip(y,q[1:]))-sum(a*b for a,b in zip(q,y[1:]))
    return sum((flags[a]>>1)*(flags[b]&1)-(flags[a]&1)*(flags[b]>>1) for a,b in zip(states,states[1:]))


def flip_distribution(values,audit):
    weights=list(map(abs,values))
    if audit:
        total=sum(weights);offset=total;row=[0]*(2*total+1);row[offset]=1
        for w in weights:
            nxt=[0]*len(row)
            for i,n in enumerate(row):
                if n:nxt[i-w]+=n;nxt[i+w]+=n
            row=nxt
        result={i-offset:n for i,n in enumerate(row) if n}
    else:
        row=Counter({0:1})
        for w in weights:
            nxt=Counter()
            for i,n in row.items():nxt[i-w]+=n;nxt[i+w]+=n
            row=nxt
        result=dict(sorted(row.items()))
    assert sum(result.values())==2**len(values) and all(result.get(-i)==n for i,n in result.items())
    return result


def summarize(blocks,audit):
    values=[b['current'] for b in blocks];obs=sum(values);den=sum(b['junctions'] for b in blocks);assert den>0;law=flip_distribution(values,audit);assert law.get(obs,0)>0;mass=2**len(values)
    return dict(observed_current=obs,junctions=den,rate_exact=str(F(1000*obs,den)),upper_exact=str(F(sum(n for i,n in law.items() if i>=obs),mass)),lower_exact=str(F(sum(n for i,n in law.items() if i<=obs),mass)),orientation_count=str(mass),distribution=[[i,str(n)] for i,n in sorted(law.items())])


def selfcheck():
    graphs=[[(0,0,1),(1,1,2),(2,2,0),(3,0,3)],[(0,0,1),(1,1,0),(2,0,2),(3,2,3),(4,3,0),(5,3,3)],[(0,0,1),(1,0,2),(2,1,2),(3,2,3),(4,1,3),(5,3,0),(6,3,4),(7,4,0)]];orientations=0
    for graph in graphs:
        original=cycles(graph,False);assert original==cycles(graph,True)
        for signs in product((False,True),repeat=len(graph)):
            data=[(i,b,a) if rev else (i,a,b) for (i,a,b),rev in zip(graph,signs,strict=True)];assert cycles(data,False)==original==cycles(data,True);ed={i:(a,b) for i,a,b in data}
            for ids in original[0]:
                opposite={i:(b,a) if i in ids else (a,b) for i,(a,b) in ed.items()};assert balanced(ids,ed)==balanced(ids,opposite)
            orientations+=1
    flags=[0,1,2,3]
    for n in range(2,5):
        for ws in product(range(4),repeat=n):assert current(ws,flags,False)==current(ws,flags,True)==-current(ws[::-1],flags,True)
    checks=0
    for values in ([0],[1,-2,0,3],[1]*8,[2,-2,4,-1,3]):
        expected=Counter(sum(s*v for s,v in zip(signs,values,strict=True)) for signs in product((-1,1),repeat=len(values)));assert flip_distribution(values,False)==flip_distribution(values,True)==expected;checks+=2**len(values)
    # Three complete paths, different lengths, endpoint balance, arbitrary boundaries.
    paths=[[0,3,1],[1,2],[2,1,3,0]];assert Counter(w[0] for w in paths)==Counter(w[-1] for w in paths)
    def kernel(pi,t):
        M=[[F() for _ in pi] for _ in pi]
        for i in range(len(pi)):
            for j in range(len(pi)):
                if i!=j:M[i][j]=F(1,len(pi)-1)*min(1,pi[j]/pi[i])
            M[i][i]=1-sum(M[i])
        K=[[(1-t)*pi[j]+t*M[i][j] for j in range(len(pi))] for i in range(len(pi))];assert all(sum(r)==1 for r in K);assert all(pi[i]*K[i][j]==pi[j]*K[j][i] for i,j in product(range(len(pi)),repeat=2));return K
    def weight(ps,ks,a,b):return prod(a[w[0]]*b[w[-1]]*prod(K[x][y] for x,y in zip(w,w[1:])) for w,K in zip(ps,ks,strict=True))
    a=[F(x,10) for x in (1,2,3,4)];b=[F(x,3) for x in (3,1,4,2)];component=[]
    for pi in ([F(x,10) for x in (1,2,3,4)],[F(x,10) for x in (4,3,2,1)]):
        ks=[kernel(pi,t) for t in (F(1,2),F(1,3),F(2,3))];f=weight(paths,ks,a,b);r=weight([w[::-1] for w in paths],ks,a,b);assert f==r>0;component.append((f,r))
    assert F(2,5)*component[0][0]+F(3,5)*component[1][0]==F(2,5)*component[0][1]+F(3,5)*component[1][1]
    # The cancellation must not be generalized to arbitrary line-specific starts.
    pi=[F(x,10) for x in (1,2,3,4)];ks=[kernel(pi,F(1,2))]*3;boundaries=[a,list(reversed(a)),a]
    f=prod(aa[w[0]]*b[w[-1]]*prod(K[x][y] for x,y in zip(w,w[1:])) for w,K,aa in zip(paths,ks,boundaries,strict=True));r=prod(aa[w[-1]]*b[w[0]]*prod(K[y][x] for x,y in zip(w,w[1:])) for w,K,aa in zip(paths,ks,boundaries,strict=True));assert f!=r
    # Directed facing control on a 3-line endpoint circulation favors positive A.
    ps=[[0,2],[2,1],[1,0]];D=[[F(1,4)*(F(4,3) if (i>>1)==(j&1) else F(2,3)) for j in range(4)] for i in range(4)];assert all(sum(row)==1 for row in D);fw=weight(ps,[D]*3,a,b);rv=weight([w[::-1] for w in ps],[D]*3,a,b);assert sum(current(w,flags,False) for w in ps)==1 and fw==4*rv
    return dict(graph_orientations=orientations,exact_sign_assignments=checks,independent_selectors=True,selection_invariant=True,balance_gate_invariant=True,raw_current_reverse_sign=True,exact_integer_tails=True,shared_boundary_nonuniform_stationary_proof=True,different_N_and_line_kernels=True,latent_mixture_invariant=True,line_specific_boundary_counterexample=True,directed_facing_positive_control=True)
