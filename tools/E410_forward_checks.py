"""Independent literal key/route/output verification, no cipher solving."""
def checked_key(pairs,maximum=3):
    if not isinstance(pairs,list) or not pairs or any(not isinstance(p,list) or len(p)!=2 for p in pairs):raise ValueError('Nonempty explicit key pairs required')
    if any(not isinstance(u,str) or not 1<=len(u)<=maximum or not isinstance(cp,str) or len(cp)!=1 for u,cp in pairs):raise ValueError('Literal units and single codepoints required')
    if pairs!=sorted(pairs) or len({u for u,c in pairs})!=len(pairs) or len({c for u,c in pairs})!=len(pairs):raise ValueError('Canonical injective key required')
    units=[u for u,c in pairs]
    if any(units[j+1].startswith(units[j]) for j in range(len(units)-1)):raise ValueError('Prefix-free key required')
    return dict(pairs)

def validate_solution(solution,queries,vocabulary):
    key=checked_key(solution['key']);routes=solution['segmentations'];words=solution['plaintext_words'];used=set()
    if len(routes)!=len(queries) or len(words)!=len(queries):raise ValueError('Every full query required')
    for query,route,word in zip(queries,routes,words):
        if not route or ''.join(route)!=query or word not in vocabulary or any(u not in key for u in route):raise ValueError('Literal full query/source word required')
        if ''.join(key[u] for u in route)!=word:raise ValueError('Key application differs from supplied output')
        used.update(route)
    if used!=set(key):raise ValueError('Unused unit assignments forbidden')
    return tuple(words)

def validate_root(root,query,vocabulary):
    key=checked_key(root['key']);units=root['units'];word=root['plaintext']
    if ''.join(units)!=query or word not in vocabulary or len(units)!=len(word):raise ValueError('Invalid local full-word root')
    if set(units)!=set(key) or any(key[u]!=c for u,c in zip(units,word)):raise ValueError('Invalid local literal mapping')
    return (tuple(units),word)
