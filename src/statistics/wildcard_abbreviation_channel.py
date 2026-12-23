"""Known marker units and copy identities, unknown replacement spellings.

Each marked action consumes any candidate substring of its declared length.
Weights depend only on marker and length. All available actions normalize,
including those not matching the observed output. A finite lexicon is explicit.
"""
from math import exp
from collections import defaultdict
from src.statistics.latent_abbreviation_channel import LatentAbbreviationChannel


class WildcardInverseLimit(RuntimeError):pass


class LengthOnlyAbbreviationChannel(LatentAbbreviationChannel):
    def __init__(self,units,max_consumption=2):
        if not units or any(not isinstance(u,str) or not u for u in units) or len(set(units))!=len(units):raise ValueError('unique nonempty marker units required')
        if not isinstance(max_consumption,int) or isinstance(max_consumption,bool) or max_consumption<1:raise ValueError('positive integer consumption bound required')
        self.units=tuple(units);self.max_consumption=max_consumption
        self.markers=tuple(('WILDCARD',length,unit) for unit in self.units for length in range(1,max_consumption+1));self.mask_cache={}

    def available(self,word,i):
        remaining=len(word)-i
        if remaining<1:raise ValueError('position outside original')
        key=min(remaining,self.max_consumption)
        if key not in self.mask_cache:self.mask_cache[key]=tuple(k for k,e in enumerate(self.markers) if e[1]<=key)
        return self.mask_cache[key]

    def choices(self,word,i,theta):
        mask=self.available(word,i);weights=[exp(theta[k]) for k in mask];den=1+sum(weights)
        return mask,((None,word[i],word[i],1/den),)+tuple((k,word[i:i+self.markers[k][1]],self.markers[k][2],w/den) for k,w in zip(mask,weights))


class FiniteLexiconInverse:
    def __init__(self,words,units,max_consumption=2,max_states=150000,max_candidates=100000):
        if len(set(words))!=len(words) or any(not isinstance(w,str) for w in words):raise ValueError('unique finite lexicon strings required')
        self.channel=LengthOnlyAbbreviationChannel(units,max_consumption);self.max_states=max_states;self.max_candidates=max_candidates
        if any(not isinstance(n,int) or isinstance(n,bool) or n<1 for n in [max_states,max_candidates]):raise ValueError('positive integer resource caps required')
        self.children=[{}];self.terminal={}
        for word in sorted(words):
            node=0
            for c in word:
                if c not in self.children[node]:self.children[node][c]=len(self.children);self.children.append({})
                node=self.children[node][c]
            self.terminal[node]=word
        self.descendant_cache={}

    def descendants(self,node):
        if node not in self.descendant_cache:
            level={node};result=[]
            for length in range(1,self.channel.max_consumption+1):
                level={child for parent in level for child in self.children[parent].values()};result.extend((length,n) for n in sorted(level))
            self.descendant_cache[node]=tuple(result)
        return self.descendant_cache[node]

    def candidates(self,raw):
        if not isinstance(raw,str):raise ValueError('string observation required')
        pending=[(0,0)];visited=set();words=set()
        while pending:
            i,node=pending.pop()
            if (i,node) in visited:continue
            visited.add((i,node))
            if len(visited)>self.max_states:raise WildcardInverseLimit('inverse-state cap, not zero support')
            if i==len(raw):
                if node in self.terminal:words.add(self.terminal[node])
                if len(words)>self.max_candidates:raise WildcardInverseLimit('candidate cap, not zero support')
                continue
            if raw[i] in self.children[node]:pending.append((i+1,self.children[node][raw[i]]))
            for unit in self.channel.units:
                if raw.startswith(unit,i):pending.extend((i+len(unit),child) for length,child in self.descendants(node))
        return tuple(sorted(words)),len(visited)
