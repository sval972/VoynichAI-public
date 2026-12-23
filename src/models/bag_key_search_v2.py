"""E066 exact radix objective; optimizer receives no plaintext targets or truth key."""
import itertools,math,random
from collections import Counter

def encode_counts(counts,powers):return sum(n*powers[i] for i,n in counts)
def invert(key):
 assert sorted(key)==list(range(len(key)))
 result=[0]*len(key)
 for i,j in enumerate(key):result[j]=i
 return result

def validate_request(r):
 assert set(r)=={'view','view_index','alphabet','fit_words','cipher_bags','base','settings'}
 assert r['settings'].get('steps') in (5000,50000) and r['settings']==dict(steps=r['settings']['steps'],start_count=4,temperature_start=20.0,temperature_end=0.2,greedy_steps=25)
 assert r['alphabet']==sorted(set(r['alphabet'])) and len(r['alphabet'])>=2
 k=len(r['alphabet']);assert r['base']>1
 for row in r['cipher_bags']:
  assert row['weight']>0 and row['counts']==sorted(row['counts']) and len({i for i,n in row['counts']})==len(row['counts'])
  assert all(0<=i<k and n>0 for i,n in row['counts']) and sum(n for i,n in row['counts'])<r['base']
 assert all(w['count']>0 and set(w['word'])<=set(r['alphabet']) and len(w['word'])<r['base'] for w in r['fit_words'])

class Objective:
 def __init__(self,request,key):
  self.request=request;self.k=len(request['alphabet']);self.powers=[request['base']**i for i in range(self.k)];self.key=list(key);invert(key)
  index={ch:i for i,ch in enumerate(request['alphabet'])};self.dictionary={encode_counts(Counter(index[ch] for ch in w['word']).items(),self.powers) for w in request['fit_words']}
  self.bags=[r['counts'] for r in request['cipher_bags']];self.weights=[r['weight'] for r in request['cipher_bags']];self.pairs=list(itertools.combinations(range(self.k),2));self.affected={}
  self.codes=[sum(n*self.powers[key[i]] for i,n in b) for b in self.bags];self.hits=[c in self.dictionary for c in self.codes];self.score=sum(n*h for n,h in zip(self.weights,self.hits))
  self.columns=[[dict(b).get(i,0) for b in self.bags] for i in range(self.k)]
 def trial(self,pair):
  i,j=pair
  if pair not in self.affected:self.affected[pair]=[(b,a-c) for b,(a,c) in enumerate(zip(self.columns[i],self.columns[j])) if a!=c]
  factor=self.powers[self.key[j]]-self.powers[self.key[i]];changes=[];delta=0
  for b,coefficient in self.affected[pair]:
   code=self.codes[b]+coefficient*factor;hit=code in self.dictionary;delta+=self.weights[b]*(hit-self.hits[b]);changes.append((b,code,hit))
  return delta,changes
 def apply(self,pair,delta,changes):
  i,j=pair;self.key[i],self.key[j]=self.key[j],self.key[i];self.score+=delta
  for b,code,hit in changes:self.codes[b]=code;self.hits[b]=hit
 def restore(self,key):
  self.key=list(key);self.codes=[sum(n*self.powers[key[i]] for i,n in b) for b in self.bags];self.hits=[c in self.dictionary for c in self.codes];self.score=sum(n*h for n,h in zip(self.weights,self.hits))

def initial_key(request,start):
 k=len(request['alphabet']);key=list(range(k));v=request['view_index']
 if start:
  random.Random(67000+10*v+start).shuffle(key);return key
 pc=Counter();cc=Counter();index={ch:i for i,ch in enumerate(request['alphabet'])}
 for row in request['fit_words']:
  for ch in row['word']:pc[index[ch]]+=row['count']
 for row in request['cipher_bags']:
  for i,n in row['counts']:cc[i]+=n*row['weight']
 for a,b in zip(sorted(range(k),key=lambda i:(-cc[i],i)),sorted(range(k),key=lambda i:(-pc[i],i))):key[a]=b
 return key

def search(request,start):
 validate_request(request);assert start in range(4);settings=request['settings'];key=initial_key(request,start);objective=Objective(request,key);initial_score=objective.score;best_score=objective.score;best_key=list(key);rng=random.Random(68000+10*request['view_index']+start);trace=[]
 for t in range(settings['steps']):
  pair=tuple(sorted(rng.sample(range(objective.k),2)));delta,changes=objective.trial(pair);temperature=20*(0.2/20)**(t/(settings['steps']-1));u=None
  if delta>=0:accepted=True
  else:u=rng.random();accepted=u<math.exp(delta/temperature)
  if accepted:
   objective.apply(pair,delta,changes)
   if objective.score>best_score:best_score=objective.score;best_key=list(objective.key)
  trace.append(dict(step=t,pair=list(pair),delta=delta,uniform=u,accepted=accepted,score=objective.score,best_score=best_score))
 objective.restore(best_key);greedy=[]
 for step in range(settings['greedy_steps']):
  deltas=[objective.trial(pair)[0] for pair in objective.pairs];best=max(deltas);selected=objective.pairs[deltas.index(best)] if best>0 else None
  if selected:delta,changes=objective.trial(selected);objective.apply(selected,delta,changes)
  greedy.append(dict(step=step,deltas=deltas,selected=list(selected) if selected else None,score=objective.score))
  if selected is None:break
 return dict(view=request['view'],start=start,initial_key=key,initial_score=initial_score,annealing_best_key=best_key,annealing_best_score=best_score,annealing=trace,greedy=greedy,final_key=objective.key,final_score=objective.score,greedy_local_optimum=greedy[-1]['selected'] is None)
