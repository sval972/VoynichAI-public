"""Counts only. No numerical placement or width fields accepted."""
from collections import defaultdict,Counter
from itertools import combinations,product
from functools import lru_cache
from typing import NamedTuple
from trace_admission import need

class Site(NamedTuple):
    face:str
    sheet:str
    split:str
    line:str
    offset:int
    kept:int
    reason:str
    cls:str|None
    pic:str|None
    trust:tuple|None

def match(edges,cap=100000):
    # Graph on rows, not occurrences. A line may occur in either role.
    adj=defaultdict(set)
    for i,j in edges:
        need(i!=j)
        adj[i].add(j)
        adj[j].add(i)
    nodes=frozenset(adj)
    def components(v):
        v=set(v)
        while v:
            s=v.pop()
            c={s}
            todo=[s]
            while todo:
                w=adj[todo.pop()]&v
                v-=w
                c|=w
                todo.extend(w)
            yield frozenset(c)
    @lru_cache(None)
    def best(v):
        if best.cache_info().misses>cap:raise OverflowError
        if len(v)<2:return ()
        i=min(v,key=lambda u:(len(adj[u]&v),u))
        a=()
        for j in sorted(adj[i]&v):
            b=((i,j),)+best(v-{i,j})
            if len(a)<len(b):a=b
            if len(a)==len(v)//2:return a
        b=best(v-{i})
        return b if len(b)>len(a) else a
    try:
        construction=best(nodes)
    except OverflowError:
        used=set()
        construction=[]
        for i,j in sorted(edges):
            if not {i,j}&used:
                construction.append((i,j))
                used.update((i,j))
    need(len({x for e in construction for x in e})==2*len(construction))
    need(all(j in adj[i] for i,j in construction))
    # Independent upper certificate: at most |U| edges touch U, then floor(size/2) in each component.
    def upper(U):
        return len(U)+sum(len(c)//2 for c in components(nodes-U))
    u=set()
    if upper(u)>len(construction):
        try:
            exposed={i for i in sorted(nodes) if len(best(nodes-{i}))==len(construction)}
            u=set().union(*(adj[i] for i in exposed))-exposed
        except OverflowError:pass
    bound=min(upper(u),upper(set()))
    need(len(construction)<=bound)
    return len(construction),bound

def eligible_pair(a,b):
    if a.cls is None or b.cls is None or a.pic is None or b.pic is None:return 'unknown'
    if a.cls!=b.cls or a.pic!=b.pic:return 'incompatible'
    return 'eligible' if a.reason==b.reason=='usable' else 'missing'

def counts(sites):
    by_face=defaultdict(list)
    sheet=defaultdict(Counter)
    reasons=defaultdict(Counter)
    by_class=defaultdict(Counter)
    trusts=defaultdict(Counter)
    pairs=Counter()
    strata=defaultdict(Counter)
    seen=set()
    for s in sites:
        need(type(s)==Site and s.kept in (0,1) and s.cls in (None,'between','within'))
        need((s.line,s.offset) not in seen and s.line.startswith(s.face+'.'))
        seen.add((s.line,s.offset))
        status='kept' if s.kept else 'omitted'
        by_face[s.face].append(s)
        reasons[s.reason][status]+=1
        by_class[s.cls or 'unknown'][status]+=1
        if s.reason=='usable':
            need(s.cls and s.pic and s.trust)
            trusts['/'.join(s.trust)][status]+=1
            sheet[s.sheet][status]+=1
    for face,ss in sorted(by_face.items()):
        need(len({(s.sheet,s.split) for s in ss})==1)
        h=sheet[ss[0].sheet]
        edges=set()
        hist=Counter()
        for a,b in product([s for s in ss if s.kept],[s for s in ss if not s.kept]):
            if a.line==b.line:continue
            c=eligible_pair(a,b)
            hist[c]+=1
            if c=='eligible':
                edges.add(tuple(sorted((a.line,b.line))))
                strata['class'][a.cls]+=1
                strata['trust']['/'.join(a.trust+b.trust)]+=1
                strata['split'][a.split]+=1
        # Rebuild totals by multiplicities within and across rows.
        def cross(vals,key):
            gross=defaultdict(Counter)
            same=defaultdict(Counter)
            for s in vals:
                k=key(s)
                gross[k][s.kept]+=1
                same[k,s.line][s.kept]+=1
            return sum(v[1]*v[0] for v in gross.values())-sum(v[1]*v[0] for v in same.values())
        known=[s for s in ss if s.cls and s.pic]
        k=lambda s:(s.cls,s.pic)
        need(cross(ss,lambda s:0)==sum(hist.values()))
        need(cross(known,lambda s:0)==sum(hist.values())-hist['unknown'])
        need(cross(known,k)==hist['eligible']+hist['missing'])
        need(cross([s for s in known if s.reason=='usable'],k)==hist['eligible'])
        n,bound=match(edges)
        hist.update(disjoint=n,upper=bound,line_edges=len(edges))
        pairs.update(hist)
        h.update(hist)
    support=[r['disjoint'] for r in sheet.values() if r['disjoint']]
    passed=sum(support)>=80 and len(support)>=15 and 4*max(support)<=sum(support)
    need(all(sum(t.values())==pairs['eligible'] for t in strata.values()))
    return dict(sites=len(seen),reasons=reasons,by_class=by_class,usable_trust=trusts,by_sheet=sheet,
                comparisons=pairs,strata=strata,faces=len(by_face),support_sheets=len(support),
                largest=max(support,default=0),capacity=passed)
