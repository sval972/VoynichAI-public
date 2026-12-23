"""Pattern-indexed equivalent of frozen E406, keeping literal domains/order."""
from tools.E406_prefix_free_blocks import segmentations,extend,parse

def pattern(sequence):
    seen={};return tuple(seen.setdefault(z,len(seen)) for z in sequence)

def solve(queries,words,maximum=3,solution_cap=50000,node_cap=500000):
    if not isinstance(queries,(list,tuple)) or not queries or any(not isinstance(q,str) or not q for q in queries) or len(set(queries))!=len(queries):raise ValueError('Distinct nonempty literal queries required')
    if not isinstance(words,(list,tuple,set,frozenset)) or any(not isinstance(w,str) or not w for w in words):raise ValueError('Literal dictionary types required')
    if any(type(v) is not int or v<1 for v in [maximum,solution_cap,node_cap]):raise ValueError('Positive exact integer limits required')
    vocabulary=sorted(set(words));index={}
    for word in vocabulary:index.setdefault(pattern(word),[]).append(word)
    domains=[]
    for q in queries:
        candidates=[]
        for units in segmentations(q,maximum):
            distinct=set(units)
            if any(a!=b and b.startswith(a) for a in distinct for b in distinct):continue
            for word in index.get(pattern(units),[]):
                key=extend(units,word,{})
                assert key is not None
                candidates.append(dict(units=list(units),plaintext=word,key=[list(z) for z in sorted(key.items())]))
        domains.append(candidates)
    found=set();nodes=0;censored=False
    class Cap(Exception):pass
    def visit(remaining,mapping):
        nonlocal nodes,censored
        if nodes>=node_cap:censored=True;raise Cap()
        nodes+=1
        if not remaining:
            found.add(tuple(sorted(mapping.items())))
            if len(found)>=solution_cap:censored=True;raise Cap()
            return
        choices=[]
        for i in remaining:
            options=[]
            for c in domains[i]:
                m=extend(c['units'],c['plaintext'],mapping)
                if m is not None:options.append(m)
            choices.append((len(options),i,options))
        count,i,options=min(choices,key=lambda z:(z[0],z[1]))
        for m in options:visit([j for j in remaining if j!=i],m)
    try:visit(list(range(len(queries))),{})
    except Cap:pass
    solutions=[]
    for key in sorted(found):
        mapping=dict(key);routes=[parse(q,mapping) for q in queries];assert all(r is not None for r in routes)
        solutions.append(dict(key=[list(z) for z in key],segmentations=[list(r) for r in routes],plaintext_words=[''.join(mapping[u] for u in r) for r in routes]))
    return dict(status='CENSORED' if censored else 'COMPLETE',solutions=solutions,solution_count_found=len(solutions),root_domains=domains,root_candidate_counts=[len(d) for d in domains],nodes=nodes,maximum_unit_length=maximum,queries=list(queries),dictionary_types=len(vocabulary),no_match_only_if_complete=not censored and not found,unique_only_if_complete=not censored and len(found)==1,unused_units_not_assigned=True)
