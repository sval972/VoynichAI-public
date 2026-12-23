def pattern(word):
    if not isinstance(word,str) or not word:raise ValueError('Nonempty literal word required')
    seen={};out=[]
    for c in word:
        if c not in seen:seen[c]=len(seen)
        out.append(seen[c])
    return tuple(out)

def extend(cipher,plain,mapping):
    if len(cipher)!=len(plain):return None
    out=dict(mapping);inverse={p:c for c,p in out.items()}
    if len(inverse)!=len(out):raise ValueError('Input map must be injective')
    for c,p in zip(cipher,plain):
        if c in out and out[c]!=p:return None
        if p in inverse and inverse[p]!=c:return None
        out[c]=p;inverse[p]=c
    return out

def solve(queries,words,solution_cap=100000,node_cap=1000000):
    if not isinstance(queries,(list,tuple)) or not queries or any(not isinstance(q,str) or not q for q in queries) or len(set(queries))!=len(queries):raise ValueError('Distinct nonempty literal query words required')
    if not isinstance(words,(list,tuple,set,frozenset)) or any(not isinstance(w,str) or not w for w in words):raise ValueError('Nonempty literal dictionary types required')
    if type(solution_cap) is not int or solution_cap<1 or type(node_cap) is not int or node_cap<1:raise ValueError('Positive exact integer search caps required')
    vocabulary=sorted(set(words));domains=[[w for w in vocabulary if pattern(w)==pattern(q)] for q in queries]
    root_counts=[len(d) for d in domains];found=set();nodes=0;censored=False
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
            feasible=[]
            for w in domains[i]:
                m=extend(queries[i],w,mapping)
                if m is not None:feasible.append((w,m))
            choices.append((len(feasible),i,feasible))
        count,i,options=min(choices,key=lambda x:(x[0],x[1]))
        if not count:return
        rest=[j for j in remaining if j!=i]
        for w,m in options:visit(rest,m)
    try:visit(list(range(len(queries))),{})
    except Cap:pass
    return dict(status='CENSORED' if censored else 'COMPLETE',partial_keys=[[list(p) for p in k] for k in sorted(found)],solution_count_found=len(found),root_candidate_counts=root_counts,query_words=list(queries),dictionary_types=len(vocabulary),nodes=nodes,used_cipher_characters=sorted(set(''.join(queries))),unused_characters_not_assigned=True,no_match_only_if_complete=not censored and not found)
