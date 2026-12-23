"""Memoized recursive offset matching without production lexical indexes."""
from functools import lru_cache
def match_word(units,text,fixed,maximum):
    minimum=sum(len(fixed[u]) if u in fixed else 1 for u in units)
    ceiling=sum(len(fixed[u]) if u in fixed else maximum for u in units)
    if not minimum<=len(text)<=ceiling:return False
    # Necessary individual value presence, independently evaluated per text.
    if any(v not in text for u,v in fixed.items() if u in units):return False
    @lru_cache(None)
    def visit(pos,offset):
        if pos==len(units):return offset==len(text)
        u=units[pos]
        if u in fixed:
            value=fixed[u]
            return text.startswith(value,offset) and visit(pos+1,offset+len(value))
        remaining_min=sum(len(fixed[v]) if v in fixed else 1 for v in units[pos+1:])
        upper=min(maximum,len(text)-offset-remaining_min)
        return any(visit(pos+1,offset+n) for n in range(1,upper+1))
    return visit(0,0)
def first_match(units,vocabulary,fixed,maximum):
    for word in sorted(set(vocabulary)):
        if match_word(units,word,fixed,maximum):return word
    return None
