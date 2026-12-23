"""E1120: two normalized same-count mask laws, no corpus I/O."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from math import log,log1p,exp,fsum,isfinite
import numpy as np
from src.statistics.productive_q_words import WordPrior,START
BOS='<BOS>';EOS='<EOS>';ROLE='ALL'

def prepare_lines(records,view,split,folds,membership,alphabet):
    selected=[];indices=set()
    for index,r in records:
        if index in indices:raise ValueError('Duplicate original source index')
        indices.add(index)
        group=r['folio_group']
        if r['split']!='train' or split[group]['split']!='train' or r['page'] not in split[group]['pages']:
            raise ValueError('Only exact original TRAIN page/group membership allowed')
        if r['view']!=view:continue
        words=[tuple(w) for w in r['tokens']]
        if len(words)<3 or any(not w or not set(w)<=set(alphabet) for w in words):raise ValueError('Original strict eligibility/alphabet failure')
        if folds[group] not in range(5):raise ValueError('Original five-fold identity required')
        selected.append(dict(source_index=index,locus=r['locus_id'],page=r['page'],group=group,fold=folds[group],words=words))
    selected.sort(key=lambda r:r['locus'])
    if [r['locus'] for r in selected]!=sorted(membership):raise ValueError('Original native membership mismatch')
    return selected

def stream_cuts(words):
    if not words or any(not w for w in words):raise ValueError('Nonempty original words required')
    stream=tuple(u for w in words for u in w);cuts=[];n=0
    for w in words[:-1]:n+=len(w);cuts.append(n)
    return stream,tuple(cuts)
def gap_context(stream,i):
    if not 0<i<len(stream):raise ValueError('Internal gap required')
    return (stream[i-2] if i>1 else BOS,stream[i-1],stream[i],stream[i+1] if i+1<len(stream) else EOS)

class GraphicGaps:
    def __init__(self,lines):
        self.total=Counter();self.pairs=defaultdict(Counter);self.quads=defaultdict(Counter);self.cache={}
        for words in lines:
            s,cuts=stream_cuts(words);cuts=set(cuts)
            for i in range(1,len(s)):
                flag=i in cuts;c=gap_context(s,i);self.total[flag]+=1;self.pairs[c[1:3]][flag]+=1;self.quads[c][flag]+=1
    def probability(self,context):
        context=tuple(context)
        if context not in self.cache:
            p=F(2*self.total[True]+1,2*sum(self.total.values())+2)
            row=self.pairs.get(context[1:3],{});p=(row.get(True,0)+20*p)/(sum(row.values())+20)
            row=self.quads.get(context,{});p=(row.get(True,0)+20*p)/(sum(row.values())+20)
            if not 0<p<1:raise ValueError('Strictly positive gap/noncut support required')
            self.cache[context]=p
        return self.cache[context]
    def probabilities(self,stream):return [float(self.probability(gap_context(stream,i))) for i in range(1,len(stream))]
    def snapshot(self):
        def counts(c):return {str(int(b)):v for b,v in sorted(c.items())}
        return dict(total=counts(self.total),pairs=[dict(context=k,counts=counts(v)) for k,v in sorted(self.pairs.items())],
            quads=[dict(context=k,counts=counts(v)) for k,v in sorted(self.quads.items())])

def add_logs(a,b):
    if a==-float('inf'):return b
    if b==-float('inf'):return a
    m=max(a,b);return m+log(exp(a-m)+exp(b-m))

class WordMaskLaw:
    def __init__(self,lines,alphabet,q='q',y='y'):
        self.alphabet=tuple(alphabet);self.q=q;self.y=y;self.qcounts=defaultdict(Counter)
        lines=list(lines);self.prior=WordPrior([(tuple(w),ROLE) for words in lines for w in words],alphabet,q)
        for words in lines:
            for previous,w in zip(words,words[1:]):self.qcounts[previous[-1]==y][w[0]==q]+=1
        self.mass=self.prior.first_mass(ROLE);self.adjusted={}
        for b in (False,True):
            c=self.qcounts[b];self.adjusted[b]=(c[True]+20*self.mass)/(sum(c.values())+20)
        self.rowcache={};self.eoscache={}
        units,ps=self.prior.lm.initial(ROLE);self.first={u:log(float(p)) for u,p in zip(units,ps)}
    def row(self,context):
        context=tuple(context)
        if context not in self.rowcache:
            ps=self.prior.lm.row(ROLE,context);self.rowcache[context]={u:log(float(p)) for u,p in zip(self.prior.lm.options,ps)}
        return self.rowcache[context]
    def weights(self,stream):
        stream=tuple(stream);n=len(stream)
        if not n or not set(stream)<=set(self.alphabet):raise ValueError('Supported nonempty fixed-alphabet stream required')
        lex=self.prior.words.get(ROLE,{});total=self.prior.totals.get(ROLE,0);matrix=[]
        for j in range(n):
            prefix=0.;context=(START,START);row=[]
            for i in range(j+1,n+1):
                u=stream[i-1]
                prefix+=self.first[u] if i==j+1 else self.row(context)[u]
                context=(context[-1],u);lm=prefix+self.row(context)['<EOS>']
                count=lex.get(stream[j:i],0)
                value=add_logs(log(count/total) if count else -float('inf'),lm)-log(2) if total else lm
                if j:
                    b=stream[j-1]==self.y;p=self.adjusted[b]
                    factor=p/self.mass if stream[j]==self.q else (1-p)/(1-self.mass)
                    value+=log(float(factor))
                if not isfinite(value) or value>1e-10:raise ValueError('Invalid proper complete-word segment density')
                row.append(value)
            matrix.append(row)
        return matrix
    def snapshot(self):
        return dict(alphabet=self.alphabet,q=self.q,y=self.y,prior=self.prior.snapshot(),first_q_mass=str(self.mass),
            qcounts=[dict(previous_y=b,counts={str(int(flag)):n for flag,n in sorted(c.items())}) for b,c in sorted(self.qcounts.items())],
            adjusted_q={str(b):str(p) for b,p in self.adjusted.items()})

def gap_weights(probabilities):
    if any(not 0<p<1 for p in probabilities):raise ValueError('Positive finite gap law required')
    n=len(probabilities)+1;prefix=[0.]
    for p in probabilities:prefix.append(prefix[-1]+log1p(-p))
    return [[prefix[i-1]-prefix[j]+(log(probabilities[i-1]) if i<n else 0.) for i in range(j+1,n+1)] for j in range(n)]

def log_sum(values):
    values=np.asarray(values,dtype=float)
    maximum=float(np.max(values)) if len(values) else -float('inf')
    return maximum+log(float(np.exp(values-maximum).sum())) if isfinite(maximum) else maximum

def partition(weights,k):
    n=len(weights)
    if not n or not 1<=k<=n or any(len(row)!=n-j or any(not isfinite(v) for v in row) for j,row in enumerate(weights)):
        raise ValueError('Complete finite nonempty segment weights and feasible k required')
    matrix=np.full((n+1,n+1),-np.inf)
    for j,row in enumerate(weights):matrix[j,j+1:]=row
    forward=np.full((k+1,n+1),-np.inf);backward=np.full_like(forward,-np.inf);forward[0,0]=0.;backward[0,n]=0.
    for t in range(1,k+1):
        for i in range(t,n+1):forward[t,i]=log_sum(forward[t-1,t-1:i]+matrix[t-1:i,i])
        for j in range(n-t,-1,-1):backward[t,j]=log_sum(matrix[j,j+1:n-t+2]+backward[t-1,j+1:n-t+2])
    z=float(forward[k,n])
    if not isfinite(z) or abs(z-float(backward[k,0]))>1e-8:raise ArithmeticError('Partition recursion disagreement')
    marginals=[]
    for i in range(1,n):
        value=fsum(exp(float(forward[t,i]+backward[k-t,i])-z) for t in range(1,k) if isfinite(forward[t,i]+backward[k-t,i]))
        if value<0 or value>1+1e-8:raise ArithmeticError('Invalid conditional marginal')
        marginals.append(value)
    residual=abs(fsum(marginals)-(k-1))
    if residual>1e-8:raise ArithmeticError('Conditional cut-count residual exceeds bound')
    return dict(log_partition=z,marginals=marginals,expected_cut_residual=residual)

def evaluate_mask(weights,cuts):
    n=len(weights);cuts=tuple(cuts)
    if cuts!=tuple(sorted(set(cuts))) or any(not 0<i<n for i in cuts):raise ValueError('Valid unique ordered internal cuts required')
    value=partition(weights,len(cuts)+1);bounds=(0,*cuts,n)
    numerator=fsum(weights[j][i-j-1] for j,i in zip(bounds,bounds[1:]));logp=numerator-value['log_partition']
    if logp>1e-8:raise ArithmeticError('Target mask probability above one')
    selected=set(cuts);brier=fsum((p-int(i in selected))**2 for i,p in enumerate(value['marginals'],1))
    return dict(**value,log_numerator=numerator,log_probability=logp,bits=-logp/log(2),brier_sum=brier)
