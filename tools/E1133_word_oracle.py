"""Independent rational original-word product and backward harmonic normalizers."""
import math
from tools.E1131_sampling_oracle import SamplingOracle
from tools.E1124_line_oracle import LineOracle
from tools.E1112_word_oracle import S,END
class WordOracle:
    def __init__(self,snapshot,deadline=None):self.h=SamplingOracle(snapshot,deadline);self.law=LineOracle(snapshot);self.ids={u:i for i,u in enumerate(self.h.gs)};self.cache={}
    def word_log(self,w,m,previous=None):
        key=(w,m,previous)
        if key in self.cache:return self.cache[key]
        self.h.ensure(m);a=0 if previous is None else 1;start=S if previous is None else ' ';prior=self.law.first if previous is None else self.law.row((previous,' '))
        normal=math.fsum(float(prior[u])*self.h.hs[m][a,self.ids[u]] for u in self.h.gs);product=prior[w[0]];context=(start,w[0])
        for u in w[1:]:product*=self.law.row(context)[u];context=(context[-1],u)
        if m==1:product*=self.law.row(context)[END];extra=0
        else:
            product*=self.law.row(context)[' '];post=self.law.row((w[-1],' '));z=math.fsum(float(post[u])*self.h.hs[m-1][1,self.ids[u]] for u in self.h.gs);extra=math.log(z)+self.h.scales[m-1]
        result=math.log(product.numerator)-math.log(product.denominator)+extra-math.log(normal)-self.h.scales[m];self.cache[key]=result;return result
def mixture_log(n,total,base):
    if total==0:return base
    a=math.log(n) if n else -math.inf;b=math.log(20)+base;hi=max(a,b);lo=min(a,b)
    return hi+math.log1p(math.exp(lo-hi))-math.log(total+20)
