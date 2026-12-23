"""Exact ideal component/spacing score; excludes finite-deck code probabilities."""
from fractions import Fraction as F
from src.statistics.context_reading_graph import ContextReadingGraph,value

class ComponentChannelGraph(ContextReadingGraph):
 def __init__(self,book,start,transition,rate,q=F(17,36),enabled=True):
  super().__init__(book,start,transition)
  if any(len(p) not in (1,2) for vs in self.reader.book.values() for p in vs):raise ValueError('one/two letter components only')
  if isinstance(rate,bool) or not isinstance(rate,(int,F)) or not 0<=rate<=1:raise ValueError('exact loss in[0,1]')
  if isinstance(q,bool) or not isinstance(q,(int,F)) or not 0<q<1:raise ValueError('exact q in(0,1)')
  if type(enabled)is not bool:raise ValueError('literal enabled flag')
  self.rate=F(rate);self.q=F(q);self.enabled=enabled
 def edges(self,tokens):
  if not isinstance(tokens,(list,tuple)) or any(not isinstance(t,str) or not t for t in tokens):raise ValueError('literal nonempty tokens')
  n=sum(len(t)+1 for t in tokens);edges=[[] for _ in range(n+1)];offset=0
  for ti,text in enumerate(tokens):
   end=offset+len(text)
   for e in self.reader.parse(text)['edges']:
    target=offset+e['end'];plain=e['plaintext'];channel=F(1)
    if self.enabled:
     channel=(F(1) if target==n-1 else self.q) if len(plain)==1 else 1-self.q
     if target<end:channel*=self.rate
    if channel:edges[offset+e['start']].append((target,plain,channel))
   barrier=1-self.rate if self.enabled and ti<len(tokens)-1 else F(1)
   if barrier:edges[end].append((end+1,'',barrier))
   offset=end+1
  return edges,n
 def stream_mass(self,edges,n,stream):
  if not isinstance(stream,str):raise ValueError('literal stream')
  forward=[{} for _ in range(n+1)];forward[0][0]=F(1)
  for i in range(n):
   for j,mass in forward[i].items():
    previous=stream[j-1] if j else None
    for end,plain,channel in edges[i]:
     if stream.startswith(plain,j):
      k=j+len(plain)
      if k<=len(stream):
       w,_=self.factor(previous,plain);forward[end][k]=forward[end].get(k,F(0))+mass*w*channel
  return forward[n].get(len(stream),F(0))
 def parse(self,tokens):
  edges,n=self.edges(tokens);states=[{} for _ in range(n+1)];previous_values=(None,)+self.alphabet
  for a in previous_values:states[n][a]=(1,F(1),F(1),1,'','')
  for i in range(n-1,-1,-1):
   for previous in previous_values:
    count=0;total=F(0);best=None;best_paths=0;minimum=maximum=None
    for end,plain,channel in edges[i]:
     w,last=self.factor(previous,plain);w*=channel;c,m,s,k,lo,hi=states[end][last]
     if not c:continue
     count+=c;total+=w*m;score=w*s;low=plain+lo;high=plain+hi
     if best is None or score>best:best=score;best_paths=k;minimum=low;maximum=high
     elif score==best:best_paths+=k;minimum=min(minimum,low);maximum=max(maximum,high)
    states[i][previous]=(count,total,best,best_paths,minimum,maximum)
  count,total,best,best_paths,lo,hi=states[0][None];selected_mass=self.stream_mass(edges,n,lo) if count else F(0)
  assert not count or 0<selected_mass<=total and best<=selected_mass
  return dict(tokens=list(tokens),paths=count,total_weight=total,best_path_weight=best,best_paths=best_paths,best_plaintext_minimum=lo,best_plaintext_maximum=hi,unique_best_plaintext=bool(count) and lo==hi,selected_plaintext=lo,selected_stream_weight=selected_mass,selected_stream_conditional_mass=selected_mass/total if count else None,score_scope='ideal component and separator score; not finite-deck likelihood or maximum aggregated plaintext')