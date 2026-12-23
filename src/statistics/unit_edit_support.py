"""All-segmentation one-unit edits as shared literal erasure signatures."""
from collections import Counter,defaultdict

def unit_heads(units):
    heads=defaultdict(list)
    for unit in sorted(set(units)):
        assert isinstance(unit,str) and unit
        heads[unit[0]].append(unit)
    return dict(heads)

def erasure_contexts(word,heads):
    """Include an empty span at every gap and every matching nonempty unit."""
    for start in range(len(word)+1):
        yield word[:start],word[start:]
        if start<len(word):
            for unit in heads.get(word[start],()):
                if word.startswith(unit,start):
                    yield word[:start],word[start+len(unit):]

class UnitEditIndex:
    """Two distinct lexical donors per signature suffice for one exclusion."""

    def __init__(self,words,units):
        self.frequency=Counter(words)
        self.heads=unit_heads(units)
        self.donors={}
        for word in self.frequency:
            for key in erasure_contexts(word,self.heads):
                previous=self.donors.get(key,())
                if word not in previous:
                    self.donors[key]=tuple(sorted((*previous,word))[:2])

    def donor(self,target,exclude_one=False):
        candidates=set()
        for key in erasure_contexts(target,self.heads):
            for word in self.donors.get(key,()):
                if word!=target or self.frequency[word]>int(exclude_one):
                    candidates.add(word)
        return min(candidates) if candidates else None

def one_unit_pair(donor,target,units):
    """Independent prefix/suffix split enumeration, with arbitrary segmentation."""
    palette=set(units)|{""}
    prefix=0
    for a,b in zip(donor,target):
        if a!=b:
            break
        prefix+=1
    suffix=0
    for a,b in zip(reversed(donor),reversed(target)):
        if a!=b:
            break
        suffix+=1
    for first in range(prefix+1):
        maximum=min(suffix,len(donor)-first,len(target)-first)
        for last in range(maximum+1):
            a=donor[first:len(donor)-last]
            b=target[first:len(target)-last]
            if a in palette and b in palette:
                return True
    return False

def direct_donors(words,targets,units,exclude_one=False):
    frequency=Counter(words)
    candidates=sorted(frequency)
    return {target:next((word for word in candidates
        if (word!=target or frequency[word]>int(exclude_one)) and one_unit_pair(word,target,units)),None)
        for target in sorted(set(targets))}
