"""Explicit joint part paths with Fraction counts, independent probability sums."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from math import lcm,log,inf
from tools.boundary_edit_oracle import IntegratedRate,first_log

def fitting_counts(rows,fit_groups,query_fold):
    result=Counter();ids=[]
    for row in rows:
        if row['group'] not in fit_groups:continue
        assert row['fold']!=query_fold
        for word in row['line'].split(' '):result[word]+=1
        ids.append({k:row[k] for k in ('source_index','locus','group','fold')})
    assert ids
    return result,ids

class PartModel:
    def __init__(self,counts):
        assert counts and all(type(n)is int and n>0 and type(w)is str and 1<=len(w)<=64 for w,n in counts.items())
        self.singletons=sum(n for w,n in counts.items() if len(w)==1);self.words={w:n for w,n in counts.items() if len(w)>1}
        self.n=sum(self.words.values());assert self.n and len(self.words)<=10000
        self.joint=defaultdict(F)
        for w,n in self.words.items():
            for i in range(1,len(w)):self.joint[(w[:i],w[i:])]+=F(n,len(w)-1)
        self.left=defaultdict(F);self.right=defaultdict(F);self.first_counts=Counter()
        for (p,s),v in self.joint.items():self.left[p]+=v;self.right[s]+=v
        for w,n in self.words.items():self.first_counts[w[0]]+=n
        assert sum(self.joint.values(),F(0))==self.n and len(self.left)+len(self.right)<=200000
        self.D=lcm(*(len(w)-1 for w in self.words))

    def snapshot(self):
        def integer(v):
            x=v*self.D;assert x.denominator==1;return x.numerator
        return dict(N=self.n,D=self.D,single_unit_parent_occurrences=self.singletons,counts=dict(sorted(self.words.items())),prefix={p:integer(v) for p,v in sorted(self.left.items())},suffix={s:integer(v) for s,v in sorted(self.right.items())},first={x:n*self.D for x,n in sorted(self.first_counts.items())})

    def novelty(self):
        possible=[(p,s) for p in sorted(self.left)[:100] for s in sorted(self.right)[:100] if p+s not in self.words]
        if not possible:return None
        p,s=possible[0];return dict(prefix=p,suffix=s,word=p+s)

    def ready(self):return self.n>=1000 and len(self.words)>=100 and self.novelty() is not None

    def score(self,w):
        f=self.first_counts[w[0]]
        if not f:return None
        v=sum((self.left.get(w[:i],F(0))*self.right.get(w[i:],F(0)) for i in range(1,len(w))),F(0))
        q=v/self.n**2;first=F(f,self.n);cond=q/first
        num=v*self.D**2;assert num.denominator==1
        return dict(conditional_remainder_log_probability=log(cond.numerator)-log(cond.denominator) if cond else -inf,raw_recomb_probability=float(q),raw_first_probability=float(first),prior_words=self.n,exact_copy_prior_count=self.words.get(w,0),recomb_numerator=num.numerator)

    def copy_log(self,w):
        n=self.first_counts[w[0]]
        if not n:return None
        return log(self.words[w])-log(n) if self.words.get(w,0) else -inf
