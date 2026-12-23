"""Bounded literal dictionary inference, injective unit-to-string model.

Local word/key relations are joined under a shared key. Any incomplete local
relation or joint search prevents a complete-search uniqueness/exclusion claim.
"""
from src.statistics.unit_expansion_crib import solve_cribs

def infer_dictionary(encoded,vocabulary,max_expansion=3,per_crib_nodes=10000,
                     per_crib_solutions=128,local_row_cap=50000,
                     total_crib_nodes=2000000,join_nodes=50000,
                     join_checks=500000,join_solutions=128):
    bounds=[max_expansion,per_crib_nodes,per_crib_solutions,local_row_cap,total_crib_nodes,join_nodes,join_checks,join_solutions]
    if any(type(v) is not int or v<1 for v in bounds):raise ValueError('Positive integer bounds required')
    if not encoded or any(not row or any(type(u) is not int or u<0 for u in row) for row in encoded):raise ValueError('Opaque integer unit words required')
    if any(type(w) is not str or not w for w in vocabulary):raise ValueError('Nonempty literal vocabulary strings required')
    words=sorted(set(vocabulary));relations=[];local_status=[];crib_nodes=0;calls=0;all_local_complete=True;global_local_stop=False
    for units in encoded:
        rows=[];complete=True;seen=set();eligible=[w for w in words if len(units)<=len(w)<=len(units)*max_expansion]
        for word in eligible:
            if global_local_stop or crib_nodes>=total_crib_nodes:
                complete=False;global_local_stop=True;break
            allowed=min(per_crib_nodes,total_crib_nodes-crib_nodes)
            result=solve_cribs([units],[word],max_expansion,allowed,per_crib_solutions)
            crib_nodes+=result['nodes'];calls+=1
            if result['status']=='CENSORED':complete=False
            for solution in result['solutions']:
                signature=tuple((u,v) for u,v in solution)
                if signature in seen:continue
                seen.add(signature);rows.append(dict(word=word,key=solution))
                if len(rows)>=local_row_cap:complete=False;break
            if len(rows)>=local_row_cap:break
        relations.append(rows);local_status.append('COMPLETE' if complete else 'CENSORED');all_local_complete &= complete
    order=sorted(range(len(encoded)),key=lambda i:(len(relations[i]),i))
    key={};used={};solutions=[];solution_set=set();nodes=0;checks=0;censored=False
    def visit(depth):
        nonlocal nodes,checks,censored
        if censored:return
        if nodes>=join_nodes:censored=True;return
        nodes+=1
        if depth==len(order):
            signature=tuple(sorted(key.items()))
            if signature not in solution_set:
                solution_set.add(signature);solutions.append([[u,v] for u,v in signature])
                if len(solutions)>=join_solutions:censored=True
            return
        for row in relations[order[depth]]:
            if checks>=join_checks:censored=True;return
            checks+=1;added=[];valid=True
            for unit,value in row['key']:
                if unit in key:
                    if key[unit]!=value:valid=False;break
                elif value in used:valid=False;break
                else:key[unit]=value;used[value]=unit;added.append((unit,value))
            if valid:visit(depth+1)
            for unit,value in reversed(added):del key[unit];del used[value]
            if censored:return
    visit(0)
    complete=all_local_complete and not censored
    return dict(status='COMPLETE' if complete else 'CENSORED',solutions=solutions,
                solutions_found=len(solutions),model_unique_key=complete and len(solutions)==1,
                crib_nodes=crib_nodes,crib_calls=calls,local_status=local_status,
                relations=relations,join_order=order,join_nodes=nodes,join_checks=checks,
                join_censored=censored,all_local_complete=all_local_complete,
                vocabulary_distinct=len(words),historical_truth_not_certified=True)
