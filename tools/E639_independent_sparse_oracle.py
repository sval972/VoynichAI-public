"""Simple dictionary/owner DFS for independent child negatives.

Shares the declared finite predicate, no adapter/bitset/compiler import. Uses
original A>=M singleton-padding scope; this is not external linguistic evidence.
"""
import time,math

def decide_sparse_oracle(units,alphabet,groups,K,max_seconds=15,max_nodes=100000):
    start=time.monotonic();nodes=0;branches=[]
    if type(K) is not int or K not in [0,1] or not 1<=len(units)<=64 or len(set(units))!=len(units) or len(alphabet)<len(units) or len(set(alphabet))!=len(alphabet):raise ValueError('Qualified original scope required')
    if not math.isfinite(max_seconds) or not 0<max_seconds<=600 or type(max_nodes) is not int or not 1<=max_nodes<=1000000:raise ValueError('Qualified budgets required')
    allowed=set(units);atoms=set(alphabet);normalized=[]
    for g in groups:
        rows=[]
        for row in g:
            key=dict(row)
            if len(key)!=len(row) or len(key)!=len(set(key.values())) or not set(key)<=allowed or any(type(v) is not str or not 1<=len(v)<=2 or not set(v)<=atoms for v in key.values()):raise ValueError('Literal injective rows required')
            rows.append(key)
        normalized.append(rows)
    def finish(status,key=None,reason=None):
        full=None
        if key is not None:
            full=dict(key);missing=[u for u in units if u not in full];fresh=[a for a in alphabet if a not in set(full.values())];assert len(fresh)>=len(missing);full.update(zip(missing,fresh));full=[[u,full[u]] for u in units]
        return dict(status=status,full_key=full,branches=branches,nodes=nodes,stop_reason=reason,seconds=time.monotonic()-start,no_parent_negative_transfer=True)
    class Censor(Exception):pass
    try:
        for special in ([None] if K==0 else units):
            allowed_twos=set() if special is None else {special}
            filtered=[[row for row in g if {u for u,v in row.items() if len(v)==2}<=allowed_twos] for g in normalized]
            if time.monotonic()-start>=max_seconds:raise Censor()
            empty=next((i for i,g in enumerate(filtered) if not g),None)
            if empty is not None:branches.append(dict(expanded_unit=special,status='IMPOSSIBLE',certificate='EMPTY_COMPLETE_FACTOR',factor_index=empty));continue
            seen=set()
            def visit(key):
                nonlocal nodes
                if nodes>=max_nodes or time.monotonic()-start>=max_seconds:raise Censor()
                nodes+=1;identity=tuple(sorted(key.items()))
                if identity in seen:return None
                seen.add(identity);owners={v:u for u,v in key.items()};pending=[]
                for g in filtered:
                    candidates=[row for row in g if all((u not in key or key[u]==v) and (v not in owners or owners[v]==u) for u,v in row.items())]
                    if not candidates:return None
                    if not any(set(row)<=set(key) for row in candidates):pending.append(candidates)
                if not pending:return key
                for row in min(pending,key=len):
                    child=dict(key);child.update(row);found=visit(child)
                    if found is not None:return found
                return None
            key=visit({})
            if key is not None:branches.append(dict(expanded_unit=special,status='POSSIBLE'));return finish('POSSIBLE',key)
            branches.append(dict(expanded_unit=special,status='IMPOSSIBLE',certificate='EXHAUSTIVE_DICTIONARY_OWNER_DFS',states=len(seen)))
        return finish('IMPOSSIBLE')
    except Censor:return finish('UNKNOWN_CENSORED',reason='TOTAL_TIME_OR_NODE_CAP')
