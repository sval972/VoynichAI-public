"""Proper EOS canonical/surface models with shared exact backoff.

Preserves the E263 mappings and spelling channel in a new implementation;
no old modules or corpus representations are rewritten. Backoff constants are
design choices, not learned historical parameters or a capacity-equivalence claim.
"""
from collections import Counter,defaultdict
from fractions import Fraction as F
from src.statistics.canonical_surface_probability import CanonicalSurfaceModel

class BackoffCanonicalSurfaceModel(CanonicalSurfaceModel):
    def __init__(self,name,raw_alphabet='abcdefghijklmnopqrstuvwxyz',alpha=F(1,10),strength=F(20)):
        super().__init__(name)
        if not isinstance(raw_alphabet,str) or not raw_alphabet or len(set(raw_alphabet))!=len(raw_alphabet) or any(c not in 'abcdefghijklmnopqrstuvwxyz' for c in raw_alphabet):
            raise ValueError('distinct lowercase alphabet required')
        for x in (alpha,strength):
            if isinstance(x,bool) or not isinstance(x,(int,F)) or x<=0:raise ValueError('exact positive smoothing required')
        self.raw_alphabet=''.join(sorted(raw_alphabet));self.mapping=dict(self.mapping)
        if any(c in self.raw_alphabet and not set(out)<=set(self.raw_alphabet) for c,out in self.mapping.items()):
            raise ValueError('expansion leaves supplied alphabet')
        self.alphabet=''.join(c for c in self.raw_alphabet if c not in self.mapping);self.options=self.alphabet+'$'
        if not self.alphabet:raise ValueError('empty canonical alphabet')
        self.alpha=F(alpha);self.strength=F(strength);self.first_counts=defaultdict(Counter);self.unigram_counts=defaultdict(Counter);self.cache={};self._fitted=False
    def fit(self,records):
        if self._fitted:raise ValueError('fit once')
        records=tuple(records)
        if not records or any(not isinstance(word,str) or any(c not in self.raw_alphabet for c in word) or role not in ('FIRST','OTHER') for word,role in records):
            raise ValueError('nonempty supported fitting records required')
        super().fit(records)
        for (role,context),counts in self.counts.items():
            self.first_counts[role,context[-1]].update(counts);self.unigram_counts[role].update(counts)
        self._fitted=True
        return self
    def next_probability(self,role,context,character):
        if not self._fitted or role not in ('FIRST','OTHER') or character not in self.options or not isinstance(context,str) or len(context)!=2 or any(c not in self.alphabet+'^' for c in context):
            raise ValueError('invalid fitted conditional query')
        key=(role,context,character)
        if key not in self.cache:
            c0=self.unigram_counts.get(role,{});p=F(c0.get(character,0))+self.alpha;p/=sum(c0.values())+len(self.options)*self.alpha
            c1=self.first_counts.get((role,context[-1]),{});p=(c1.get(character,0)+self.strength*p)/(sum(c1.values())+self.strength)
            c2=self.counts.get((role,context),{});p=(c2.get(character,0)+self.strength*p)/(sum(c2.values())+self.strength)
            self.cache[key]=p
        return self.cache[key]
    def stop_probability_lower_bound(self):
        if not self._fitted:raise ValueError('fit required')
        N=self.total_training_characters
        return self.alpha/(N+len(self.options)*self.alpha)*(self.strength/(N+self.strength))**2
    def prefix_probability(self,y,role):
        if not self._fitted or role not in ('FIRST','OTHER') or not isinstance(y,str) or any(c not in self.alphabet for c in y):raise ValueError('invalid fitted canonical prefix')
        p=F(1);context='^^'
        for c in y:p*=self.next_probability(role,context,c);context=(context+c)[-2:]
        return p
