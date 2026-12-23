"""E064 exact fit-only constrained word decoding."""
from collections import Counter
from fractions import Fraction
from functools import lru_cache
UNK='<UNK>'
BOS='<BOS>'
def verse_key(tid):
 f=tid.split('|')
 if len(f)!=4 or not f[3].isdigit():raise ValueError('Invalid token ID')
 return '|'.join(f[:3])
def segments(words,ids):
 if len(words)!=len(ids):raise ValueError('Words/IDs mismatch')
 result=[]
 for w,tid in zip(words,ids):
  key=verse_key(tid)
  if not result or result[-1][0]!=key:result.append((key,[]))
  result[-1][1].append(w)
 return result
class WordModel:
 def __init__(self,sequences):
  self.words=Counter(w for seq in sequences for w in seq);assert self.words and not ({UNK,BOS}&set(self.words))
  self.n=sum(self.words.values());self.k=len(self.words)+1;self.transitions=Counter();self.contexts=Counter()
  for seq in sequences:
   previous=BOS
   for w in seq:self.transitions[(previous,w)]+=1;self.contexts[previous]+=1;previous=w
 @lru_cache(maxsize=None)
 def unigram(self,w):
  assert w==UNK or w in self.words
  return Fraction(2*self.words[w]+1,2*self.n+self.k)
 @lru_cache(maxsize=None)
 def probability(self,previous,w):return (self.transitions[(previous,w)]+20*self.unigram(w))/(self.contexts[previous]+20)
 def state(self):return dict(n=self.n,k=self.k,words=dict(sorted(self.words.items())),contexts=dict(sorted(self.contexts.items())),transitions=[[a,b,n] for (a,b),n in sorted(self.transitions.items())])
def decode(model,candidate_sets):
 assert candidate_sets and all(cs and cs==sorted(set(cs)) for cs in candidate_sets)
 uni=[min(cs,key=lambda w:(-model.words[w],w)) for cs in candidate_sets];scores={BOS:Fraction(1)};ways={BOS:1};backs=[]
 for candidates in candidate_sets:
  next_scores={};next_ways={};back={}
  for w in candidates:
   options={p:score*model.probability(p,w) for p,score in scores.items()};best=max(options.values());ties=sorted(p for p,value in options.items() if value==best)
   next_scores[w]=best;next_ways[w]=sum(ways[p] for p in ties);back[w]=ties[0]
  backs.append(back);scores=next_scores;ways=next_ways
 best=max(scores.values());ends=sorted(w for w,score in scores.items() if score==best);w=ends[0];path=[]
 for back in reversed(backs):path.append(w);w=back[w]
 assert w==BOS
 return dict(unigram=uni,bigram=list(reversed(path)),best_probability=[best.numerator,best.denominator],optimal_paths=sum(ways[w] for w in ends))
