"""Exact weighted reading paths. Scores define an artificial conditional path model,
not a historical cipher likelihood, a plaintext posterior mode, or a translation."""
from fractions import Fraction
from src.statistics.reading_graph import ReadingGraph

def value(x):
 if isinstance(x,bool) or not isinstance(x,(int,Fraction)) or x<=0:raise ValueError('strictly positive exact rational')
 return Fraction(x)

class ContextReadingGraph:
 def __init__(self,book,start,transition):
  self.reader=ReadingGraph(book)
  self.alphabet=tuple(sorted(set(''.join(p for v in self.reader.book.values() for p in v))))
  if set(start)!=set(self.alphabet):raise ValueError('complete start weights')
  if set(transition)!={(a,b) for a in self.alphabet for b in self.alphabet}:raise ValueError('complete transitions')
  self.start={a:value(start[a]) for a in self.alphabet}
  self.transition={k:value(v) for k,v in transition.items()}
 def factor(self,previous,plain):
  score=Fraction(1)
  for c in plain:
   score*=self.start[c] if previous is None else self.transition[previous,c]
   previous=c
  return score,previous
 def edges(self,tokens):
  if not isinstance(tokens,(list,tuple)) or any(not isinstance(t,str) or not t for t in tokens):raise ValueError('literal nonempty tokens; empty list allowed')
  n=sum(len(t)+1 for t in tokens);edges=[[] for _ in range(n+1)];offset=0
  for text in tokens:
   g=self.reader.parse(text)
   for e in g['edges']:
    edges[offset+e['start']].append((offset+e['end'],e['plaintext']))
   end=offset+len(text);edges[end].append((end+1,''));offset=end+1
  assert offset==n
  return edges,n
 def stream_mass(self,edges,n,stream):
  forward=[{} for _ in range(n+1)];forward[0][0]=Fraction(1)
  for i in range(n):
   for j,mass in forward[i].items():
    previous=stream[j-1] if j else None
    for end,plain in edges[i]:
     if stream.startswith(plain,j):
      k=j+len(plain)
      if k<=len(stream):
       w,_=self.factor(previous,plain)
       forward[end][k]=forward[end].get(k,Fraction(0))+mass*w
  return forward[n].get(len(stream),Fraction(0))
 def parse(self,tokens):
  edges,n=self.edges(tokens);states=[{} for _ in range(n+1)];previous_values=(None,)+self.alphabet
  for a in previous_values:states[n][a]=(1,Fraction(1),Fraction(1),1,'','')
  for i in range(n-1,-1,-1):
   for previous in previous_values:
    count=0;total=Fraction(0);best=None;best_paths=0;minimum=maximum=None
    for end,plain in edges[i]:
     w,last=self.factor(previous,plain);c,m,s,k,lo,hi=states[end][last]
     if not c:continue
     count+=c;total+=w*m;score=w*s;low=plain+lo;high=plain+hi
     if best is None or score>best:best=score;best_paths=k;minimum=low;maximum=high
     elif score==best:best_paths+=k;minimum=min(minimum,low);maximum=max(maximum,high)
    states[i][previous]=(count,total,best,best_paths,minimum,maximum)
  count,total,best,best_paths,lo,hi=states[0][None]
  selected_mass=self.stream_mass(edges,n,lo) if count else Fraction(0)
  assert not count or 0<selected_mass<=total and best<=selected_mass
  return dict(tokens=list(tokens),paths=count,total_weight=total,best_path_weight=best,best_paths=best_paths,best_plaintext_minimum=lo,best_plaintext_maximum=hi,unique_best_plaintext=bool(count) and lo==hi,selected_plaintext=lo,selected_stream_weight=selected_mass,selected_stream_conditional_mass=selected_mass/total if count else None,score_scope='artificial conditional parsing model; maximum path, not maximum aggregated plaintext')

def uniform_weights(book):
 a=tuple(sorted(set(''.join(p for values in book.values() for p in values))))
 return {c:Fraction(1) for c in a},{(c,d):Fraction(1) for c in a for d in a}
