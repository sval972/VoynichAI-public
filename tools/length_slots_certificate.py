"""Finite decision proof on anonymous per-panel length sets."""
from collections import Counter


def prepare(panels):
    for panel in panels:
        assert panel and all(type(row) is list and row==sorted(set(row)) and
                            all(type(v) is int and v>0 for v in row) for row in panel)
    universe=sorted({v for panel in panels for row in panel for v in row} or {1})
    return [[row or universe for row in panel] for panel in panels]


def histogram(panels,single):
    h=Counter()
    for p in panels:h|=Counter(row[0] for row in p if not single or len(row)==1)
    return h


def match(panel,slots):
    owners={}
    for i in range(len(panel)):
        visited=set();left=set()
        def augment(t):
            left.add(t)
            for j,k in enumerate(slots):
                if j in visited or k not in panel[t]:continue
                visited.add(j)
                if j not in owners or augment(owners[j]):
                    owners[j]=t
                    return True
            return False
        if not augment(i):
            return sorted(set().union(*(panel[t] for t in left))),None
    return None,[next(j for j,t in owners.items() if t==i) for i in range(len(panel))]


def witness(panels,h):
    slots=sorted(h.elements())
    matches=[match(p,slots)[1] for p in panels]
    assert all(x is not None for x in matches)
    return dict(slots=slots,assignments=matches)


def solve(raw,budget=1400,cap=30):
    panels=prepare(raw)
    h=histogram(panels,True)
    sets={tuple(row) for p in panels for row in p}|{tuple(sorted(set().union(*p))) for p in panels}
    demands={s:max(sum(set(row)<=set(s) for row in p) for p in panels) for s in sets}
    used=set();pack=[]
    for s in sorted(sets,key=lambda s:(-demands[s],len(s),s)):
        if used.isdisjoint(s):pack.append(list(s));used.update(s)
    record=dict(witness=witness(panels,histogram(panels,False)),proof=None,disjoint_pack=pack,stop="bounds")
    if max(h.total(),max(map(len,panels)),sum(demands[tuple(s)] for s in pack))>cap or len(record["witness"]["slots"])<=cap:return record
    nodes=0
    def search(now):
        nonlocal nodes
        nodes+=1
        if nodes>budget:raise TimeoutError
        slots=sorted(now.elements())
        for i,p in enumerate(panels):
            s,_=match(p,slots)
            if s is None:continue
            need=sum(set(row)<=set(s) for row in p)
            deficit=need-sum(now[k] for k in s)
            assert deficit>0
            children=[]
            if now.total()+deficit<=cap:
                for k in s:
                    trial=now.copy();trial[k]+=1
                    child=search(trial)
                    if child is None:return None
                    children.append(child)
            return [i,s,children]
        record["witness"]=witness(panels,now)
        return None
    try:record["proof"]=search(h);record["stop"]="complete"
    except TimeoutError:record["stop"]="node_limit"
    return record
