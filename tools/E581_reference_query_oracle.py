from tools.E574_independent_word_relations import word_relation
def compatible(a,b):
    k=dict(a)
    if any(u in k and k[u]!=v for u,v in b):return None
    k.update(b)
    return tuple(sorted(k.items())) if len(set(k.values()))==len(k) else None
def possible(cover,constraints,length):
    states={tuple(map(tuple,f)) for f in cover};attempts=0
    for word,raw in constraints:
        rows=word_relation(word,raw,length);new=set()
        for a in states:
            for b in rows:
                attempts+=1
                if attempts>1000000:return None
                merged=compatible(a,b)
                if merged is not None:new.add(merged)
        states=new
        if not states:return False
    return bool(states)
