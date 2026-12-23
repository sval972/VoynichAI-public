"""Necessary local word constraint with immutable supplied partial values.

Feasible local completions need not agree across words. No unique key claim.
"""
def feasible_word(units,text,fixed,max_expansion=16,max_nodes=5000):
    if not units or any(type(u) is not int or u<0 for u in units) or type(text) is not str or not text:
        raise ValueError('Nonempty literal word and opaque units required')
    if any(type(v) is not int or v<1 for v in [max_expansion,max_nodes]):
        raise ValueError('Positive bounds required')
    if any(type(u) is not int or u<0 or type(v) is not str or not 1<=len(v)<=max_expansion for u,v in fixed.items()):
        raise ValueError('Valid bounded partial key required')
    if len(set(fixed.values()))!=len(fixed):raise ValueError('Injective fixed key required')
    stack=[(0,0,dict(fixed))];nodes=0
    while stack:
        if nodes>=max_nodes:
            return dict(classification='UNKNOWN_CENSORED',nodes=nodes,witness_added_values=None)
        pos,offset,key=stack.pop();nodes+=1
        if pos==len(units):
            if offset==len(text):
                return dict(classification='FEASIBLE_LOCAL_WITNESS',nodes=nodes,
                            witness_added_values=[[u,key[u]] for u in sorted(key) if u not in fixed])
            continue
        u=units[pos]
        if u in key:
            value=key[u]
            if text[offset:offset+len(value)]==value:stack.append((pos+1,offset+len(value),key))
            continue
        ceiling=min(max_expansion,len(text)-offset-(len(units)-pos-1))
        children=[]
        for length in range(1,ceiling+1):
            value=text[offset:offset+length]
            if value in key.values():continue
            updated=dict(key);updated[u]=value;children.append((pos+1,offset+length,updated))
        stack.extend(reversed(children))
    return dict(classification='INFEASIBLE_COMPLETE_LOCAL',nodes=nodes,witness_added_values=None)
