"""Coherent donor decisions with invariant queries. Exact reachable sets by component."""
from ue_law import *
from itertools import groupby
def blocks(rows):
    for j,r in enumerate(rows):
        a=r['a'];i=0
        for k,b in enumerate([*r['d'],True]):
            if b:
                yield j,i,a[i:k+1]
                i=k+1
def realize(a,bits):
    z=set();w=a[0]
    for j,t in enumerate(a[1:]):
        if bits>>j&1:z.add(w);w=''
        w+=t
    z.add(w)
    return z
def solve(rows,T,data,cap=200000):
    weight=weights(rows,T)
    signs=defaultdict(Counter);known={}
    for i,v in T.items():
        h=rows[i]['h']
        for j,t in enumerate(v):
            signs[t][h]+=weight[i] if j==0 else -weight[i]/(len(v)-1)
            known[t,h]=data[i][j]['kind']
    W={};H={};base=F();C=Counter()
    for t,u in signs.items():
        if len(u)>1:
            assert all(known[t,h]=='D' for h in u)
            C['multi']+=1;continue
        h,w=next(iter(u.items()))
        k=known[t,h];C[k]+=1
        if k!='D':base+=w
        if k=='optional':W[t]=w;H[t]=h
    assert base==F(stats(rows,data)['rates']['D'][2])
    parts={};links=defaultdict(set)
    for j,i,a in blocks(rows):
        if len(a)==1:continue
        choices={}
        for b in range(1<<(len(a)-1)):
            v=frozenset(t for t in realize(a,b) if t in W and H[t]!=rows[j]['h'])
            choices.setdefault(v,b)
        if len(choices)==1:
            assert not next(iter(choices))
            continue
        parts[j,i]=choices
        for v in choices:
            for t in v:links[t].add((j,i))
    assert set(links)==set(W)
    todo=set(W);components=[];B=[{},{}];bounds=[base,base]
    while todo:
        ts={min(todo)};edges=set()
        while True:
            edges={k for t in ts for k in links[t]}
            nxt={t for e in edges for v in parts[e] for t in v}
            if nxt==ts:break
            ts=nxt
        todo-=ts
        states={frozenset():()};keys=sorted(edges)
        complete=True
        for key in keys:
            if len(states)*len(parts[key])>cap:complete=False;break
            states={v|p:seq+(b,) for v,seq in states.items() for p,b in parts[key].items()}
        if complete:
            def effect(v):return -sum((W[t] for t in sorted(v)),F())
            for k,fn in enumerate((min,max)):
                best=fn(states,key=effect);bounds[k]+=effect(best)
                B[k].update(zip(keys,states[best]))
        else:
            for k,fn in enumerate((min,max)):bounds[k]+=sum(fn(0,-W[t]) for t in ts)
        components.append([len(ts),len(keys),len(states),complete])
    examples=[]
    for k,spec in enumerate(B):
        lex=defaultdict(set)
        for j,r in enumerate(rows):
            # Rebuild from all explicit and chosen break indices independently.
            breaks={0,len(r['a'])}
            start=0
            for i,c in enumerate(r['d']):
                if c or spec.get((j,start),0)>>(i-start)&1:breaks.add(i+1)
                if c:start=i+1
            u=sorted(breaks)
            for a,b in zip(u,u[1:]):
                lex[''.join(r['a'][a:b])].add(r['h'])
        v=sum(weight[i]*x for i,x in contrast(rows,T,lambda t,h:absent(lex[t],h)).items())
        assert bounds[0]<=v<=bounds[1]
        if all(t[-1] for t in components):assert v==bounds[k]
        examples.append([str(v),[[a,b,m] for (a,b),m in sorted(spec.items()) if m]])
    assert examples[0] and examples[1]
    return dict(bounds=list(map(str,bounds)),attained=examples,components=components,classes=C,blocks=len(parts),
                optional_signs=[sum(w<0 for w in W.values()),sum(w==0 for w in W.values()),sum(w>0 for w in W.values())])
