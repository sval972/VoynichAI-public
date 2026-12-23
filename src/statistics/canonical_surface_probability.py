"""Proper token models with deterministic expansion and a normalized surface channel."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from math import log2

MAPPINGS={'RAW':{},'ABBREV_A':{'f':'te','p':'ke'},'ABBREV_B':{'f':'ke','p':'te'},'ALLOGRAPH_A':{'f':'t','p':'k'},'ALLOGRAPH_B':{'f':'k','p':'t'}}

def transform(word,mapping):
    if not isinstance(word,str) or len(word)>4096 or any(c not in 'abcdefghijklmnopqrstuvwxyz' for c in word):raise ValueError('bounded lowercase surface token required')
    out=[];compressed=set();offset=0
    for c in word:
        part=mapping.get(c,c)
        if c in mapping:compressed.add(offset)
        out.append(part);offset+=len(part)
    return ''.join(out),compressed

def pieces(canonical,mapping):
    inverse={v:k for k,v in mapping.items()};i=0;out=[]
    while i<len(canonical):
        found=next((p for p in inverse if canonical.startswith(p,i)),None)
        if found is None:i+=1;continue
        end=i+len(found);out.append(dict(start=i,end=end,piece=found,alias=inverse[found],position='START' if i==0 else 'INNER',next=canonical[end] if end<len(canonical) else '$'));i=end
    return out

def bits(probability):
    if probability<=0:raise ValueError('positive probability required')
    return log2(probability.denominator)-log2(probability.numerator)

class CanonicalSurfaceModel:
    def __init__(self,name):
        if name not in MAPPINGS:raise ValueError('registered model name required')
        self.name=name;self.mapping=MAPPINGS[name];self.alphabet=''.join(c for c in 'abcdefghijklmnopqrstuvwxyz' if c not in self.mapping);self.options=self.alphabet+'$';self.counts=defaultdict(Counter);self.channel=defaultdict(Counter);self.pooled=defaultdict(Counter);self.total_training_characters=0
    def fit(self,records):
        if self.total_training_characters or self.counts:raise ValueError('fit once')
        for word,role in records:
            if role not in ('FIRST','OTHER'):raise ValueError('original line role required')
            y,compressed=transform(word,self.mapping);context='^^'
            for c in y+'$':self.counts[role,context][c]+=1;self.total_training_characters+=1;context=(context+c)[-2:]
            for p in pieces(y,self.mapping):
                flag=p['start'] in compressed;self.channel[role,p['piece'],p['position'],p['next']][flag]+=1;self.pooled[p['piece']][flag]+=1
        return self
    def next_probability(self,role,context,character):
        if role not in ('FIRST','OTHER') or character not in self.options or len(context)!=2:raise ValueError('invalid conditional query')
        counts=self.counts.get((role,context),{});return F(10*counts.get(character,0)+1,10*sum(counts.values())+len(self.options))
    def canonical_probability(self,y,role):
        if any(c not in self.alphabet for c in y):raise ValueError('not a canonical token')
        prob=F(1);context='^^'
        for c in y+'$':prob*=self.next_probability(role,context,c);context=(context+c)[-2:]
        return prob
    def compressed_probability(self,role,piece):
        key=(role,piece['piece'],piece['position'],piece['next']);counts=self.channel.get(key,self.pooled.get(piece['piece'],{}));return F(2*counts.get(True,0)+1,2*sum(counts.values())+2)
    def surface_probability(self,word,role):
        y,compressed=transform(word,self.mapping);prob=F(1)
        for p in pieces(y,self.mapping):
            q=self.compressed_probability(role,p);prob*=q if p['start'] in compressed else 1-q
        return y,prob
    def probability(self,word,role):
        y,surface=self.surface_probability(word,role);return self.canonical_probability(y,role)*surface
    def score(self,word,role):
        y,p=self.surface_probability(word,role);c=self.canonical_probability(y,role);total=c*p
        return dict(canonical=y,canonical_probability=[c.numerator,c.denominator],surface_probability=[p.numerator,p.denominator],total_probability=[total.numerator,total.denominator],canonical_nll_bits=bits(c),surface_nll_bits=bits(p),nll_bits=bits(total))
    def surface_variants(self,y,role):
        if any(c not in self.alphabet for c in y):raise ValueError('not canonical')
        rows=[('',F(1))];ptr=0
        for p in pieces(y,self.mapping):
            prefix=y[ptr:p['start']];q=self.compressed_probability(role,p);rows=[(s+prefix+text,prob*weight) for s,prob in rows for text,weight in ((p['piece'],1-q),(p['alias'],q))];ptr=p['end']
        return [(s+y[ptr:],p) for s,p in rows]
    def stop_probability_lower_bound(self):return F(1,10*self.total_training_characters+len(self.options))
