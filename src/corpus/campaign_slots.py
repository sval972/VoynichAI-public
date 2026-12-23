"""Zattera's clear-word slot view, retaining structural alternatives."""
from functools import lru_cache
import re


SLOTS = ("qsd","oy","lr","kptf","SC","KPTF","eEB","sd","oa","iJU","dlrmn","y")
SUBSTITUTIONS = (("ckh","K"),("cfh","F"),("cth","T"),("cph","P"),
                 ("ch","C"),("sh","S"),("eee","B"),("ee","E"),("iii","U"),("ii","J"))
MOVES = (("y",1,11),("d",0,10),("d",7,10),("r",2,10),("l",2,10),
         ("o",1,8),("d",0,7),("s",0,7))


def preferred_prefix(s):
    positions = [""]*12
    cursor = 0
    for i,options in enumerate(SLOTS):
        if cursor < len(s) and s[cursor] in options:
            positions[i] = s[cursor]
            cursor += 1
    for value,start,end in MOVES:
        if positions[start]==value and not any(positions[start+1:end+1]):
            positions[start], positions[end] = "",value
    return positions, cursor


def assignments(s):
    """All increasing single-pass slot choices. These do not alter the spelling."""
    positions = [()]
    for c in s:
        positions = [p+(i,) for p in positions for i,chars in enumerate(SLOTS)
                     if (not p or i>p[-1]) and c in chars]
    return positions


@lru_cache(maxsize=8192)
def project(word):
    if not re.fullmatch("[a-z]+",word):
        return None
    s = word
    for source,target in SUBSTITUTIONS:
        s = s.replace(source,target)
    if any(c not in "".join(SLOTS) for c in s):
        return None
    first, cut = preferred_prefix(s)
    category = "regular" if cut==len(s) else "unstructured"
    preferred = [first]
    if 1<cut<len(s)-1:
        second, rest = preferred_prefix(s[cut:])
        if cut+rest==len(s):
            category = "separable"
            preferred.append(second)
    # Enumerate alternative single chains and all admissible two-chain cuts separately.
    single = assignments(s)
    double = {k:len(assignments(s[:k]))*len(assignments(s[k:])) for k in range(2,len(s)-1)}
    return dict(spelling=s,classification=category,preferred=preferred,
                single_count=len(single),separable_counts={k:n for k,n in double.items() if n})
