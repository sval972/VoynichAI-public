"""Literal prefix-free injective block substitution; no linguistic assumptions."""
from itertools import product


def segmentations(word, maximum):
    if not isinstance(word, str) or not word:
        raise ValueError('Nonempty literal word required')
    if type(maximum) is not int or maximum < 1:
        raise ValueError('Positive integer maximum required')
    def rec(offset, route):
        if offset == len(word):
            yield tuple(route)
            return
        for size in range(1, min(maximum, len(word)-offset)+1):
            yield from rec(offset+size, route+[word[offset:offset+size]])
    return list(rec(0, []))


def extend(units, plain, mapping):
    if len(units) != len(plain):
        return None
    out = dict(mapping)
    inverse = {v:k for k,v in out.items()}
    if len(inverse) != len(out):
        raise ValueError('Input map must be injective')
    if any(a != b and b.startswith(a) for a in out for b in out):
        raise ValueError('Input map must be prefix-free')
    for unit, cp in zip(units, plain):
        if unit in out and out[unit] != cp:
            return None
        if cp in inverse and inverse[cp] != unit:
            return None
        if unit not in out and any(k.startswith(unit) or unit.startswith(k) for k in out):
            return None
        out[unit] = cp
        inverse[cp] = unit
    return out


def parse(word, mapping):
    route=[]; offset=0
    while offset < len(word):
        matches=[u for u in mapping if word.startswith(u,offset)]
        if len(matches)!=1:
            return None
        unit=matches[0];route.append(unit);offset+=len(unit)
    return tuple(route)


def solve(queries, words, maximum=3, solution_cap=50000, node_cap=500000):
    if not isinstance(queries,(list,tuple)) or not queries or any(not isinstance(q,str) or not q for q in queries) or len(set(queries))!=len(queries):
        raise ValueError('Distinct nonempty literal queries required')
    if not isinstance(words,(list,tuple,set,frozenset)) or any(not isinstance(w,str) or not w for w in words):
        raise ValueError('Literal dictionary types required')
    if any(type(v) is not int or v<1 for v in [maximum,solution_cap,node_cap]):
        raise ValueError('Positive exact integer limits required')
    vocabulary=sorted(set(words)); bylength={}
    for w in vocabulary:bylength.setdefault(len(w),[]).append(w)
    domains=[]
    for q in queries:
        candidates=[]
        for units in segmentations(q,maximum):
            for w in bylength.get(len(units),[]):
                key=extend(units,w,{})
                if key is not None:
                    candidates.append(dict(units=list(units),plaintext=w,key=[list(z) for z in sorted(key.items())]))
        domains.append(candidates)
    found=set(); nodes=0; censored=False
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
        mapping=dict(key);routes=[parse(q,mapping) for q in queries]
        assert all(r is not None for r in routes)
        solutions.append(dict(key=[list(z) for z in key],segmentations=[list(r) for r in routes],plaintext_words=[''.join(mapping[u] for u in r) for r in routes]))
    return dict(status='CENSORED' if censored else 'COMPLETE',solutions=solutions,solution_count_found=len(solutions),root_domains=domains,root_candidate_counts=[len(d) for d in domains],nodes=nodes,maximum_unit_length=maximum,queries=list(queries),dictionary_types=len(vocabulary),no_match_only_if_complete=not censored and not found,unique_only_if_complete=not censored and len(found)==1,unused_units_not_assigned=True)
