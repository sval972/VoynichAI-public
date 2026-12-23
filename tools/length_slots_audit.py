"""Independent certificate replay; no optimizer or matching call."""
from collections import Counter


def verify(raw,record,cap=30):
    alphabet={v for panel in raw for row in panel for v in row}
    assert all(type(v) is int and v>0 for v in alphabet)
    p=[[frozenset(row) or frozenset(alphabet or {1}) for row in panel] for panel in raw]
    assert p and all(p) and all(row==sorted(set(row)) for panel in raw for row in panel)
    w=record["witness"];slots=w["slots"]
    assert all(type(v) is int and v>0 for v in slots)
    for panel,chosen in zip(p,w["assignments"],strict=True):
        assert len(chosen)==len(set(chosen))==len(panel) and all(type(j) is int and 0<=j<len(slots) for j in chosen)
        assert all(slots[j] in s for s,j in zip(panel,chosen,strict=True))
    h=Counter()
    for v in alphabet or {1}:h[v]=max(sum(s=={v} for s in panel) for panel in p)
    lo=max(sum(h.values()),max(map(len,p)))
    packed=set();bound=0
    for seq in record["disjoint_pack"]:
        assert seq==sorted(set(seq)) and seq and set(seq)<=set(h) and packed.isdisjoint(seq)
        packed.update(seq)
        bound+=max(sum(s<=set(seq) for s in panel) for panel in p)
    lo=max(lo,bound)
    def check(node,assigned):
        i,seq,children=node
        assert type(i) is int and 0<=i<len(p) and seq==sorted(set(seq)) and seq and set(seq)<=set(h)
        scarce=set(seq)
        demand=sum(s<=scarce for s in p[i])
        shortage=demand-sum(assigned[k] for k in seq)
        assert shortage>0
        if sum(assigned.values())+shortage>cap:assert children==[]
        else:
            for k,child in zip(seq,children,strict=True):
                extended=assigned.copy();extended[k]+=1
                check(child,extended)
    if record["proof"] is not None:
        check(record["proof"],h)
        lo=max(lo,cap+1)
    hi=len(slots)
    assert lo<=hi and record["stop"] in ("bounds","node_limit","complete")
    return dict(interval=[lo,hi],decision="excluded" if lo>cap else "feasible" if hi<=cap else "unresolved",
                search_status=record["stop"])
