"""Independent finite forward key enumeration, never producer parsing or joining."""
from itertools import product,combinations,permutations

def keys(maximum):
    units=[''.join(z) for n in range(1,maximum+1) for z in product('xy',repeat=n)]
    result=[]
    for size in [1,2]:
        for selected in combinations(units,size):
            if any(a!=b and b[:len(a)]==a for a in selected for b in selected):continue
            for values in permutations('AB',size):result.append(tuple(sorted(zip(selected,values))))
    return result

def forward(queries,key):
    output=[];routes=[];used=set()
    for q in queries:
        offset=0;word=[];route=[]
        while offset<len(q):
            options=[(u,c) for u,c in key if q[offset:offset+len(u)]==u]
            if len(options)!=1:return None
            u,c=options[0];offset+=len(u);word.append(c);route.append(u);used.add(u)
        output.append(''.join(word));routes.append(route)
    if used!={u for u,c in key}:return None
    return dict(key=[list(z) for z in key],segmentations=routes,plaintext_words=output)

def canonical(solutions):
    return sorted((tuple(tuple(z) for z in s['key']),tuple(tuple(r) for r in s['segmentations']),tuple(s['plaintext_words'])) for s in solutions)
