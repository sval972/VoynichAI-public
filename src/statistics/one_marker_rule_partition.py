"""Unexecuted complete one-marker prefix-mask reference, binary64 approximate."""
from collections import Counter,defaultdict
from fractions import Fraction as F
import numpy as np

class OneMarkerPartitionNumericalError(RuntimeError):pass

class OneMarkerRulePartition:
 def __init__(self,word_counts,units,bound,rules=(),weights=None,background=F(1,1000),alpha=F(1,10)):
  if not word_counts or any(not isinstance(w,str) or not w or type(n) is not int or n<1 for w,n in word_counts.items()):raise ValueError('nonempty words/positive integer counts required')
  if type(bound) is not int or bound<1:raise ValueError('positive bound required')
  self.alphabet=tuple(sorted({c for w in word_counts for c in w}));self.columns={c:i for i,c in enumerate(self.alphabet)};self.bound=bound;self.units=tuple(units);self.rules=tuple(tuple(r) for r in rules);self.weights=tuple(F(1) for r in self.rules) if weights is None else tuple(weights);self.background=background;self.alpha=alpha
  if len(set(self.units))!=len(self.units) or any(not isinstance(u,str) or not u for u in self.units):raise ValueError('unique nonempty units required')
  if len(set(self.rules))!=len(self.rules) or any(len(r)!=2 or not isinstance(r[0],str) or not r[0] or len(r[0])>bound or any(c not in self.columns for c in r[0]) or r[1] not in self.units for r in self.rules):raise ValueError('unique bounded alphabet/unit rules required')
  if len(self.weights)!=len(self.rules) or any(not isinstance(w,(F,int)) or isinstance(w,bool) or w<=0 for w in (*self.weights,background,alpha)):raise ValueError('positive exact rational parameters required')
  self.weights=tuple(F(w) for w in self.weights);self.background=F(background);self.alpha=F(alpha);self.counts=defaultdict(Counter)
  for word,n in word_counts.items():
   ctx=(None,None)
   for c in (*word,None):self.counts[ctx][c]+=n;ctx=ctx[1],c
  N=len(self.alphabet)
  def row(ctx):
   cts=self.counts.get(ctx,{});den=sum(cts.values())+self.alpha*(N+1);vals=np.array([float((cts.get(c,0)+self.alpha)/den) for c in (*self.alphabet,None)])
   if not np.all(np.isfinite(vals)) or not np.all(vals>0) or abs(float(vals.sum())-1)>1e-12:raise OneMarkerPartitionNumericalError('source row cannot be represented reliably in binary64')
   return vals
  self.initial=row((None,None));self.bos=np.stack([row((None,c)) for c in self.alphabet]);self.core=np.stack([row((a,b)) for a in self.alphabet for b in self.alphabet]).reshape(N,N,N+1);self.stop=[]
  current=self.core[:,:,-1].copy();first=self.bos[:,-1].copy();initial=float(self.initial[-1])
  for t in range(bound+1):
   self.stop.append((current,first,initial))
   if t<bound:
    initial=float(np.dot(self.initial[:-1],first));first=np.sum(self.bos[:,:-1]*current,axis=1);current=np.einsum('ijk,jk->ij',self.core[:,:,:-1],current,optimize=False)
  self.children=[{}];self.terminals=[[]]
  for i,(spelling,unit) in enumerate(self.rules):
   node=0
   for c in spelling:
    if c not in self.children[node]:self.children[node][c]=len(self.children);self.children.append({});self.terminals.append([])
    node=self.children[node][c]
   self.terminals[node].append(i)
  self.partitions=self._partition()
 def _exact_next(self,ctx,c):
  row=self.counts.get(ctx,{});return (row.get(c,0)+self.alpha)/(sum(row.values())+self.alpha*(len(self.alphabet)+1))
 def _stop_probability(self,t,ctx):
  core,first,initial=self.stop[t]
  if ctx==(None,None):return initial
  if ctx[0] is None:return float(first[self.columns[ctx[1]]])
  return float(core[self.columns[ctx[0]],self.columns[ctx[1]]])
 def _partition(self):
  out=defaultdict(float);stack=[(0,0,(None,None),F(1),())]
  while stack:
   node,depth,ctx,prefix,mask=stack.pop();mask=tuple(sorted((*mask,*self.terminals[node])))
   if depth:
    terminal=float(prefix*self._exact_next(ctx,None))
    if terminal==0:raise OneMarkerPartitionNumericalError('positive terminal-prefix mass below binary64 range')
    out[depth,mask]+=terminal
   if depth==self.bound:continue
   for c in self.alphabet:
    nextctx=ctx[1],c;mass=prefix*self._exact_next(ctx,c)
    if c in self.children[node]:stack.append((self.children[node][c],depth+1,nextctx,mass,mask));continue
    value=float(mass)
    if value==0:raise OneMarkerPartitionNumericalError('positive divergent-prefix mass below binary64 range')
    for t in range(self.bound-depth):
     term=value*self._stop_probability(t,nextctx)
     if term==0:raise OneMarkerPartitionNumericalError('positive continuation mass below binary64 range')
     out[depth+1+t,mask]+=term
  for n in range(1,self.bound+1):
   if abs(sum(p for (k,mask),p in out.items() if k==n)-self.stop[n][2])>1e-12:raise OneMarkerPartitionNumericalError('prefix partition does not conserve source length mass')
  return dict(out)
 def _word_probability(self,word):
  ctx=(None,None);mass=F(1)
  for c in (*word,None):mass*=self._exact_next(ctx,c);ctx=ctx[1],c
  return mass
 def _mask(self,word):return tuple(i for i,(spelling,unit) in enumerate(self.rules) if word.startswith(spelling))
 def analyze(self,observation):
  if not isinstance(observation,str) or len(observation)>1:raise ValueError('empty or one-codepoint observation required')
  M=len(self.units);bg=[0.]*(M*self.bound);chosen=[0.]*len(self.rules);literal=0.;contexts=defaultdict(float);lengths=defaultdict(float);components=[]
  if not observation:return dict(evidence=float(self._exact_next((None,None),None)),supported=True,length_posterior={0:1.},chosen_rules=tuple(chosen),chosen_background=tuple(bg),chosen_literals=0.,context_counts={},arithmetic='BINARY64_PREFIX_PARTITION_APPROXIMATE_NOT_EXACT')
  def den(n,mask):return F(1)+M*n*self.background+sum((self.weights[i] for i in mask),F())
  if observation in self.units:
   ui=self.units.index(observation)
   for (n,mask),mass in self.partitions.items():
    term=mass*float(self.background/den(n,mask))
    if term==0:raise OneMarkerPartitionNumericalError('positive background mass below binary64 range')
    bg[ui*self.bound+n-1]+=term;contexts[n,mask]+=term;lengths[n]+=term;components.append(dict(kind='BACKGROUND',length=n,mask=mask,mass=term))
  for i,(spelling,unit) in enumerate(self.rules):
   if unit!=observation:continue
   n=len(spelling);mask=self._mask(spelling);term=float(self._word_probability(spelling)*self.weights[i]/den(n,mask))
   if term==0:raise OneMarkerPartitionNumericalError('positive rule mass below binary64 range')
   chosen[i]+=term;contexts[n,mask]+=term;lengths[n]+=term;components.append(dict(kind='RULE',rule=i,length=n,mask=mask,mass=term))
  if observation in self.columns:
   mask=self._mask(observation);literal=float(self._word_probability(observation)/den(1,mask))
   if literal==0:raise OneMarkerPartitionNumericalError('positive literal mass below binary64 range')
   contexts[1,mask]+=literal;lengths[1]+=literal;components.append(dict(kind='LITERAL',length=1,mask=mask,mass=literal))
  z=sum(lengths.values());supported=z>0
  return dict(evidence=z,supported=supported,length_posterior={n:p/z for n,p in sorted(lengths.items())} if supported else {},chosen_rules=tuple(p/z if supported else 0. for p in chosen),chosen_background=tuple(p/z if supported else 0. for p in bg),chosen_literals=literal/z if supported else 0.,context_counts={ctx:p/z for ctx,p in contexts.items() if p>0} if supported else {},components=components,arithmetic='BINARY64_PREFIX_PARTITION_APPROXIMATE_NOT_EXACT',no_dictionary_or_source_length_conditioning=True)
