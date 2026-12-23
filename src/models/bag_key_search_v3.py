"""E066 exact radix objective; optimizer receives no plaintext targets or truth key."""
import itertools,math,random
from collections import Counter

def encode_counts(counts,powers):return sum(n*powers[i] for i,n in counts)
def invert(key):
 assert sorted(key)==list(range(len(key)))
 result=[0]*len(key)
 for i,j in enumerate(key):result[j]=i
 return result

def allowed_pair(request,pair):
 part=request['partition']
 return part is None or ((pair[0] in part['cipher'])==(pair[1] in part['cipher']))

def validate_request(r):
 assert set(r)=={'view','view_index','alphabet','fit_words','cipher_bags','base','settings','initial_keys','partition'}
 assert r['settings'].get('steps') in (5000,50000) and r['settings']==dict(steps=r['settings']['steps'],start_count=4,temperature_start=20.0,temperature_end=0.2,greedy_steps=25)
 assert r['alphabet']==sorted(set(r['alphabet'])) and len(r['alphabet'])>=2
 k=len(r['alphabet']);assert r['base']>1
 assert len(r['initial_keys'])==4 and all(sorted(key)==list(range(k)) for key in r['initial_keys'])
 part=r['partition']
 if part is not None:
  assert set(part)=={'cipher','plain'} and part['cipher']==sorted(set(part['cipher'])) and part['plain']==sorted(set(part['plain']))
  assert 0<len(part['cipher'])==len(part['plain'])<k and all(0<=i<k for i in part['cipher']+part['plain'])
  assert all({key[i] for i in part['cipher']}==set(part['plain']) for key in r['initial_keys'])
 assert any(allowed_pair(r,p) for p in itertools.combinations(range(k),2))
 for row in r['cipher_bags']:
  assert row['weight']>0 and row['counts']==sorted(row['counts']) and len({i for i,n in row['counts']})==len(row['counts'])
  assert all(0<=i<k and n>0 for i,n in row['counts']) and sum(n for i,n in row['counts'])<r['base']
 assert all(w['count']>0 and set(w['word'])<=set(r['alphabet']) and len(w['word'])<r['base'] for w in r['fit_words'])

class Objective:
 def __init__(self,request,key):
  self.request=request;self.k=len(request['alphabet']);self.powers=[request['base']**i for i in range(self.k)];self.key=list(key);invert(key)
  index={ch:i for i,ch in enumerate(request['alphabet'])};self.dictionary={encode_counts(Counter(index[ch] for ch in w['word']).items(),self.powers) for w in request['fit_words']}
  self.bags=[r['counts'] for r in request['cipher_bags']];self.weights=[r['weight'] for r in request['cipher_bags']];self.pairs=[p for p in itertools.combinations(range(self.k),2) if allowed_pair(request,p)];self.affected={}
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

def initial_key(request,start):return list(request['initial_keys'][start])

def search(request,start):
 validate_request(request);assert start in range(4);settings=request['settings'];key=initial_key(request,start);objective=Objective(request,key);initial_score=objective.score;best_score=objective.score;best_key=list(key);rng=random.Random(68000+10*request['view_index']+start);trace=[]
 for t in range(settings['steps']):
  pair=tuple(sorted(rng.sample(range(objective.k),2)))
  while not allowed_pair(request,pair):pair=tuple(sorted(rng.sample(range(objective.k),2)))
  delta,changes=objective.trial(pair);temperature=20*(0.2/20)**(t/(settings['steps']-1));u=None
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
