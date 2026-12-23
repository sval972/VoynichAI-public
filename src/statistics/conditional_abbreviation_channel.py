"""Normalized P(surface | supplied editorial expansion), not unknown-text decoding.

Nonempty literal/marked actions consume nonempty canonical strings. Composite
marks, overlapping expansions and identical emitted paths remain separate.
"""
from fractions import Fraction as F
from collections import Counter,defaultdict
from math import log2

LITERAL,MARKED='LITERAL','MARKED'


def aligned_events(record):
    chunks=record['outside_chunks'];spans=record['spans']
    if len(chunks)!=len(spans)+1:raise ValueError('chunk count mismatch')
    events=[];raw=[];expanded=[];position=0
    for i,chunk in enumerate(chunks):
        if not isinstance(chunk,str):raise ValueError('string chunk required')
        for c in chunk:
            events.append((('START' if position==0 else 'INNER'),(LITERAL,c,c)));position+=1
        raw.append(chunk);expanded.append(chunk)
        if i<len(spans):
            surface=spans[i]['facs']['text'];canonical=spans[i]['dipl']['text']
            if not surface or not canonical:raise ValueError('nonempty aligned markers required')
            events.append((('START' if position==0 else 'INNER'),(MARKED,canonical,surface)))
            raw.append(surface);expanded.append(canonical);position+=len(canonical)
    if ''.join(raw)!=record['facs'] or ''.join(expanded)!=record['dipl']:raise ValueError('source reconstruction mismatch')
    return events


class ConditionalAbbreviationChannel:
    def __init__(self, variant='FULL', alpha=F(1,2)):
        if variant not in ('FULL','MODE','FULL_POSITION'):raise ValueError('unknown variant')
        self.variant=variant;self.alpha=F(alpha)
        if self.alpha<=0:raise ValueError('positive smoothing required')
        self.pooled=Counter();self.contexts={'START':Counter(),'INNER':Counter()};self.markers=()

    def fit(self, records):
        if self.pooled:raise ValueError('already fitted')
        for record in records:
            for context,event in aligned_events(record):self.pooled[event]+=1;self.contexts[context][event]+=1
        marked=sorted(e for e in self.pooled if e[0]==MARKED)
        if self.variant=='MODE':
            bysign=defaultdict(list)
            for event in marked:bysign[event[2]].append(event)
            marked=sorted(min(events,key=lambda e:(-self.pooled[e],e[1])) for events in bysign.values())
        self.markers=tuple(marked);self.by_initial=defaultdict(list)
        for event in self.markers:self.by_initial[event[1][0]].append(event)
        return self

    def choices(self, canonical, position):
        if not 0<=position<len(canonical):raise ValueError('canonical position outside string')
        c=canonical[position];available=[(LITERAL,c,c)]+[e for e in self.by_initial.get(c,()) if canonical.startswith(e[1],position)]
        weights=[self.pooled[e]+self.alpha for e in available];total=sum(weights,F())
        probs=[w/total for w in weights]
        if self.variant=='FULL_POSITION':
            ctx=self.contexts['START' if position==0 else 'INNER'];cw=[ctx[e]+self.alpha for e in available];ct=sum(cw,F())
            probs=[(p+w/ct)/2 for p,w in zip(probs,cw)]
        assert sum(probs,F())==1
        return tuple(zip(available,probs))

    def probability(self, surface, canonical):
        """Sum all action paths producing exactly the observed surface."""
        if not isinstance(surface,str) or not isinstance(canonical,str):raise ValueError('string inputs required')
        if not canonical:return F(surface=='')
        cells=[defaultdict(F) for _ in range(len(canonical)+1)];cells[0][0]=F(1)
        for i in range(len(canonical)):
            choices=self.choices(canonical,i)
            for j,mass in cells[i].items():
                for event,p in choices:
                    if surface.startswith(event[2],j):cells[i+len(event[1])][j+len(event[2])]+=mass*p
        return cells[-1].get(len(surface),F())

    def score(self, surface, canonical):
        p=self.probability(surface,canonical)
        return dict(probability_fraction=[p.numerator,p.denominator],supported=bool(p),nll_bits=log2(p.denominator)-log2(p.numerator) if p else None)

    def model_counts(self):
        return dict(variant=self.variant,alpha=[self.alpha.numerator,self.alpha.denominator],markers=[list(e) for e in self.markers],pooled=[dict(event=list(e),count=n) for e,n in sorted(self.pooled.items())],contexts={c:[dict(event=list(e),count=n) for e,n in sorted(counts.items())] for c,counts in self.contexts.items()})
