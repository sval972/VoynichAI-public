"""Independent scalar mask calculations and suffix-sum word logs."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from math import log,log1p,exp,fsum,isfinite
from tools.E1112_word_oracle import OraclePrior,S,END

def context(s,i):return (s[i-2] if i>=2 else '<BOS>',s[i-1],s[i],s[i+1] if i+1<len(s) else '<EOS>')
def cuts_for(words):
    s=tuple(u for word in words for u in word);cuts=[];offset=0
    for w in words:
        offset+=len(w)
        if offset<len(s):cuts.append(offset)
    return s,tuple(cuts)
def gap_counts(lines):
    counts=[Counter(),defaultdict(Counter),defaultdict(Counter)]
    for words in lines:
        stream,cuts=cuts_for(words)
        for i in range(1,len(stream)):
            c=context(stream,i);flag=i in cuts;counts[0][flag]+=1;counts[1][c[1:3]][flag]+=1;counts[2][c][flag]+=1
    def pack(c):return {str(int(b)):n for b,n in sorted(c.items())}
    return dict(total=pack(counts[0]),pairs=[dict(context=k,counts=pack(v)) for k,v in sorted(counts[1].items())],
        quads=[dict(context=k,counts=pack(v)) for k,v in sorted(counts[2].items())])
def gap_probabilities(snapshot,s):
    total=snapshot['total'];pair={tuple(r['context']):r['counts'] for r in snapshot['pairs']};quad={tuple(r['context']):r['counts'] for r in snapshot['quads']};result=[]
    for i in range(1,len(s)):
        c=context(s,i);p=F(2*total.get('1',0)+1,2*sum(total.values())+2)
        a=pair.get(c[1:3],{});p=F(a.get('1',0),sum(a.values())+20)+F(20,sum(a.values())+20)*p
        a=quad.get(c,{});p=F(a.get('1',0),sum(a.values())+20)+F(20,sum(a.values())+20)*p
        assert 0<p<1;result.append(float(p))
    return result
def graphic_weights(ps):
    n=len(ps)+1;out=[]
    # Independent direct accounting, no prefix subtraction.
    for j in range(n):
        out.append([fsum(log1p(-ps[t-1]) for t in range(j+1,i))+(log(ps[i-1]) if i<n else 0.) for i in range(j+1,n+1)])
    return out
class WordOracle:
    def __init__(self,snapshot,qcounts):
        self.prior=OraclePrior(snapshot,'q');self.mass=self.prior.mass('ALL',True);self.qcounts=qcounts;self.adjust={};self.cache={}
        for b in (False,True):
            c=qcounts.get(b,{});self.adjust[b]=(c.get(True,0)+20*self.mass)/(sum(c.values())+20)
    def rowlog(self,state):
        state=tuple(state)
        if state not in self.cache:self.cache[state]={u:log(float(p)) for u,p in zip(self.prior.options,self.prior.vector('ALL',state))}
        return self.cache[state]
    def weights(self,s):
        n=len(s);units,ps=self.prior.first('ALL');first={u:log(float(p)) for u,p in zip(units,ps)};cumulative=[0.]*(n+1)
        for i in range(n):cumulative[i+1]=cumulative[i]+(self.rowlog(s[i-2:i])[s[i]] if i>=2 else 0.)
        lex=self.prior.lex.get('ALL',{});total=sum(lex.values());out=[]
        for j in range(n):
            row=[]
            for i in range(j+1,n+1):
                lm=first[s[j]]
                if i-j>=2:lm+=self.rowlog((S,s[j]))[s[j+1]]+cumulative[i]-cumulative[j+2]
                last=(S,s[j]) if i-j==1 else s[i-2:i];lm+=self.rowlog(last)[END]
                count=lex.get(tuple(s[j:i]),0)
                if total and count:
                    lexical=log(count/total);hi=max(lexical,lm);lo=min(lexical,lm);value=hi+log1p(exp(lo-hi))-log(2)
                else:value=lm-log(2) if total else lm
                if j:
                    a=self.adjust[s[j-1]=='y'];factor=a/self.mass if s[j]=='q' else (1-a)/(1-self.mass);value+=log(float(factor))
                row.append(value)
            out.append(row)
        return out

def logsum(xs):
    xs=list(xs);m=max(xs,default=-float('inf'))
    return m+log(fsum(exp(x-m) for x in xs)) if isfinite(m) else m
def evaluate(weights,cuts):
    n=len(weights);k=len(cuts)+1;tail=[[-float('inf')]*(n+1) for _ in range(k+1)];tail[0][n]=0.
    for t in range(1,k+1):
        for j in reversed(range(n-t+1)):
            tail[t][j]=logsum(weights[j][i-j-1]+tail[t-1][i] for i in range(j+1,n-t+2))
    head=[[-float('inf')]*(n+1) for _ in range(k+1)];head[0][0]=0.
    for end in range(1,n+1):
        for t in range(1,min(k,end)+1):head[t][end]=logsum(head[t-1][j]+weights[j][end-j-1] for j in range(t-1,end))
    z=tail[k][0];assert abs(z-head[k][n])<=1e-8
    marginals=[fsum(exp(head[t][i]+tail[k-t][i]-z) for t in range(1,k) if isfinite(head[t][i]+tail[k-t][i])) for i in range(1,n)]
    residual=abs(fsum(marginals)-(k-1));assert residual<=1e-8
    bounds=(0,*cuts,n);numerator=fsum(weights[a][b-a-1] for a,b in zip(bounds,bounds[1:]));logp=numerator-z
    return dict(log_partition=z,marginals=marginals,expected_cut_residual=residual,log_numerator=numerator,log_probability=logp,
        bits=-logp/log(2),brier_sum=fsum((v-int(i in cuts))**2 for i,v in enumerate(marginals,1)))
