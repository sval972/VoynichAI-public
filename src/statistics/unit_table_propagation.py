"""Finite injective unit substitution via table support and singleton propagation.

Independent of the relational join, word-first backtracker and closed-set
refinement. Target units need not all be used. No strings are normalized.
"""
from collections import defaultdict
from time import monotonic


def solve(queries,dictionary,node_cap=10000,solution_cap=256,seconds=180,table_row_cap=200000):
    queries=list(queries);dictionary=list(dictionary)
    if any(not isinstance(w,str) or not w for w in queries+dictionary):raise ValueError('Nonempty literal word sequences required')
    for cap in [node_cap,solution_cap,table_row_cap]:
        if type(cap) is not int or cap<1:raise ValueError('Positive integer bounds required')
    if type(seconds) not in [int,float] or not 0<seconds<float('inf'):raise ValueError('Positive finite time bound required')
    started=monotonic();deadline=started+seconds;nodes=0;passes=0;rows_built=0;keys=[];reason=None
    by_length=defaultdict(list)
    for word in sorted(set(dictionary)):by_length[len(word)].append(word)
    units=sorted(set(''.join(queries)));target=set(''.join(dictionary));relations=[];root_counts=[]
    class Bound(Exception):pass
    def check():
        nonlocal reason
        if monotonic()>deadline:reason='TIME';raise Bound()
    try:
        for query in dict.fromkeys(queries):
            check();scope=tuple(sorted(set(query)));positions={c:query.index(c) for c in scope};rows=[]
            for word in by_length[len(query)]:
                values=tuple(word[positions[c]] for c in scope)
                if len(set(values))!=len(scope):continue
                mapped=dict(zip(scope,values))
                if any(mapped[c]!=v for c,v in zip(query,word)):continue
                rows.append(values);rows_built+=1
                if rows_built>table_row_cap:reason='TABLE_ROWS';raise Bound()
            relations.append((scope,tuple(rows)));root_counts.append(len(rows))

        def propagate(domains,tables):
            nonlocal passes
            while True:
                check();passes+=1;changed=False;kept=[]
                for scope,rows in tables:
                    remaining=tuple(row for row in rows if all(v in domains[u] for u,v in zip(scope,row)))
                    if not remaining:return None,None
                    kept.append((scope,remaining))
                    for i,u in enumerate(scope):
                        supported={row[i] for row in remaining};restricted=domains[u]&supported
                        if not restricted:return None,None
                        if restricted!=domains[u]:domains[u]=restricted;changed=True
                singletons=[next(iter(values)) for values in domains.values() if len(values)==1]
                if len(singletons)!=len(set(singletons)):return None,None
                used=set(singletons)
                for u,values in domains.items():
                    if len(values)>1:
                        remaining=values-used
                        if not remaining:return None,None
                        if remaining!=values:domains[u]=remaining;changed=True
                tables=kept
                if not changed:return domains,tables

        def visit(domains,tables):
            nonlocal nodes,reason
            check()
            if nodes>=node_cap:reason='NODES';raise Bound()
            nodes+=1;domains,tables=propagate(domains,tables)
            if domains is None:return
            candidates=[u for u in units if len(domains[u])>1]
            if not candidates:
                key=[[u,next(iter(domains[u]))] for u in units];mapping=dict(key)
                assert len(set(mapping.values()))==len(mapping) and all(''.join(mapping[u] for u in q) in set(dictionary) for q in queries)
                keys.append(key)
                if len(keys)>=solution_cap:reason='SOLUTIONS';raise Bound()
                return
            chosen=min(candidates,key=lambda u:(len(domains[u]),u))
            for value in sorted(domains[chosen]):
                child={u:set(values) for u,values in domains.items()};child[chosen]={value};visit(child,tables)
        visit({u:set(target) for u in units},relations)
    except Bound:pass
    return dict(status='COMPLETE' if reason is None else 'CENSORED_'+reason,partial_keys=sorted(keys),nodes=nodes,propagation_passes=passes,root_candidate_counts=root_counts,table_rows_built=rows_built,seconds=monotonic()-started,unseen_target_units_unassigned=True)
