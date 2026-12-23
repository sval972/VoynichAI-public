"""Forward-enumerated rational edit paths and unnormalized polynomial audit."""
import math
from collections import defaultdict
from fractions import Fraction as F
import numpy as np

def paths(word,alphabet):
    """Distinct operation paths stay separate, including repeated-position paths."""
    L=len(word);G=len(alphabet);yield word,F(1,4)
    for i in range(L):
        for u in alphabet:yield word[:i]+u+word[i+1:],F(1,4*L*G)
    for i in range(L+1):
        for u in alphabet:yield word[:i]+u+word[i:],F(1,4*(L+1)*G)
    for i in range(L):yield word[:i]+word[i+1:],F(1,4*L)

class EditMemory:
    def __init__(self,alphabet):self.alphabet=tuple(alphabet);self.mass=defaultdict(F);self.first=defaultdict(F);self.n=0;self.occurrences=[]
    def score(self,w):
        if not self.n:return None
        q=self.mass.get(w,F(0));p=self.first[w[0]];assert p>0
        return dict(raw_edit_probability=float(q/self.n),raw_first_probability=float(p/self.n),conditional_remainder_log_probability=math.log(q.numerator)-math.log(q.denominator)-math.log(p.numerator)+math.log(p.denominator) if q else -math.inf,prior_words=self.n,exact_copy_prior_count=self.occurrences.count(w))
    def observe(self,w):
        assert w and not set(w)-set(self.alphabet)
        for v,p in paths(w,self.alphabet):
            if v:self.mass[v]+=p;self.first[v[0]]+=p
        self.n+=1;self.occurrences.append(w)
        if len(self.mass)>2000000:raise ValueError('Original audit dictionary cap')
    def copy_log(self,w):
        donors=[s for s in self.occurrences if s[0]==w[0]]
        if not donors:return None
        n=donors.count(w)
        return math.log(n)-math.log(len(donors)) if n else -math.inf

def first_log(kernel,w,m,previous=None):
    h=kernel.h;h.ensure(m);prior=kernel.law.first if previous is None else kernel.law.row((previous,' '));a=0 if previous is None else 1;terms={u:float(prior[u])*float(h.hs[m][a,kernel.ids[u]]) for u in h.gs};return math.log(terms[w[0]])-math.log(math.fsum(terms.values()))

class IntegratedRate:
    def __init__(self):self.logs=np.array([0.]);self.n=0;self.work=0
    def add(self,log_ratio):
        n=self.n+1;old=self.logs;out=np.full(n+1,-math.inf);out[0]=old[0];out[-1]=old[-1]+log_ratio
        if n>1:out[1:-1]=np.logaddexp(old[1:],old[:-1]+log_ratio)
        self.logs=out;self.n=n;self.work+=n+1
    def log_integral(self):
        n=self.n;terms=[v+math.lgamma(k+1)+math.lgamma(n-k+1)-math.lgamma(n+2) for k,v in enumerate(self.logs)];top=max(terms);return top+math.log(math.fsum(math.exp(v-top) for v in terms))
