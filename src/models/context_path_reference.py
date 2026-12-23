"""Independent full-path rational reference, without production backpointers."""
from fractions import Fraction
from functools import lru_cache

def decoder(state):
 counts=state['words'];contexts=state['contexts'];trans={(a,b):n for a,b,n in state['transitions']}
 @lru_cache(None)
 def prob(a,b):return (Fraction(trans.get((a,b),0))+20*Fraction(2*counts.get(b,0)+1,2*state['n']+state['k']))/(contexts.get(a,0)+20)
 def run(candidate_sets):
  frontier={'<BOS>':(Fraction(1),(),1)}
  for cs in candidate_sets:
   nxt={}
   for w in cs:
    options=[(score*prob(prev,w),path+(w,),ways) for prev,(score,path,ways) in frontier.items()];best=max(x[0] for x in options);tops=[x for x in options if x[0]==best];chosen=min(tops,key=lambda x:tuple(reversed(x[1])));nxt[w]=(best,chosen[1],sum(x[2] for x in tops))
   frontier=nxt
  top=max(r[0] for r in frontier.values());ties=[r for r in frontier.values() if r[0]==top];chosen=min(ties,key=lambda r:tuple(reversed(r[1])));return dict(unigram=[min(cs,key=lambda w:(-counts.get(w,0),w)) for cs in candidate_sets],bigram=list(chosen[1]),best_probability=[top.numerator,top.denominator],optimal_paths=sum(r[2] for r in ties))
 return run
