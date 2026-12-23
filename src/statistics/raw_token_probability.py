"""Fixed-memory, properly terminated literal token probabilities without a length oracle."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from math import log2

class RawTokenProbability:
    def __init__(self,order,alphabet='abcdefghijklmnopqrstuvwxyz'):
        if order not in (1,2,3,4):raise ValueError('registered orders1..4 only')
        if not alphabet or len(set(alphabet))!=len(alphabet) or any(c not in 'abcdefghijklmnopqrstuvwxyz' for c in alphabet):raise ValueError('unique lowercase alphabet required')
        self.order=order;self.alphabet=alphabet;self.options=alphabet+'$';self.counts=defaultdict(Counter);self.total=0;self.fitted=False
    def fit(self,records):
        if self.fitted:raise ValueError('fit once')
        for word,role in records:
            self.check(word,role);context='^'*self.order
            for c in word+'$':self.counts[role,context][c]+=1;self.total+=1;context=(context+c)[-self.order:]
        self.fitted=True;return self
    def check(self,word,role):
        if not isinstance(word,str) or len(word)>4096 or any(c not in self.alphabet for c in word) or role not in ('FIRST','OTHER'):raise ValueError('bounded literal word and original role required')
    def next_probability(self,role,context,c):
        if role not in ('FIRST','OTHER') or len(context)!=self.order or c not in self.options:raise ValueError('invalid conditional query')
        counts=self.counts.get((role,context),{});return F(10*counts.get(c,0)+1,10*sum(counts.values())+len(self.options))
    def prefix_probability(self,word,role):
        self.check(word,role);context='^'*self.order;out=F(1)
        for c in word:out*=self.next_probability(role,context,c);context=(context+c)[-self.order:]
        return out
    def probability(self,word,role):
        self.check(word,role);context=('^'*self.order+word)[-self.order:];return self.prefix_probability(word,role)*self.next_probability(role,context,'$')
    def score(self,word,role):
        p=self.probability(word,role);return dict(probability=[p.numerator,p.denominator],nll_bits=log2(p.denominator)-log2(p.numerator))
    def EOS_lower_bound(self):return F(1,10*self.total+len(self.options))
