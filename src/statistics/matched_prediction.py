"""E017 fixed train-vocabulary boundary predictors and calibration streams."""
from collections import Counter,defaultdict
import hashlib,math
from src.statistics.development_models import seeded
MODELS=['U','CTX','EDGE'];ALPHA=.5;STRENGTH=20.0

def examples(unitwindows):
 out=[]
 for wi,window in enumerate(unitwindows):
  if len(window)!=4 or any(not word for word in window):raise ValueError('Four nonempty tokens required')
  for j in range(3):
   a,b=window[j],window[j+1];out.append({'window_index':wi,'position':j,'x':a[-1],'y':b[0],'c':(min(3,len(a)),min(3,len(b)),j)})
 return out

class BoundaryPredictor:
 def __init__(self,training):
  if not training:raise ValueError('Nonempty fitting examples required')
  self.vocabulary=sorted({e['y'] for e in training});self.ids={v:i+1 for i,v in enumerate(self.vocabulary)};self.A=len(self.vocabulary)+1;self.n=len(training)
  self.y=Counter();self.cy=defaultdict(Counter);self.xy=defaultdict(Counter);self.endings=set()
  for e in training:
   c=tuple(e['c']);x=e['x'];y=self.ids[e['y']];self.y[y]+=1;self.cy[c][y]+=1;self.xy[(x,c)][y]+=1;self.endings.add(x)
  self.cn={c:sum(v.values()) for c,v in self.cy.items()};self.xn={c:sum(v.values()) for c,v in self.xy.items()}
 def probabilities(self,target,c,x):
  if not 0<=target<self.A:raise ValueError('Target outside fitted alphabet')
  c=tuple(c);u=(self.y[target]+ALPHA)/(self.n+ALPHA*self.A);ctx=(self.cy.get(c,{}).get(target,0)+STRENGTH*u)/(self.cn.get(c,0)+STRENGTH);edge=(self.xy.get((x,c),{}).get(target,0)+STRENGTH*ctx)/(self.xn.get((x,c),0)+STRENGTH)
  return {'U':u,'CTX':ctx,'EDGE':edge}
 def predict(self,e):
  y=self.ids.get(e['y'],0);c=tuple(e['c']);p=self.probabilities(y,c,e['x']);assert all(0<x<=1 for x in p.values())
  return {'target_id':y,'known_target':y!=0,'probabilities':p,'bits':{k:-math.log2(v) for k,v in p.items()},'unseen_control':c not in self.cn,'unseen_edge_context':(e['x'],c) not in self.xn,'unseen_ending':e['x'] not in self.endings}
 def snapshot(self):
  return {'vocabulary':self.vocabulary,'alphabet_with_unknown':self.A,'fitting_examples':self.n,'outcome_counts':[self.y[i] for i in range(self.A)],
   'controls':[{'c':list(c),'n':self.cn[c],'outcomes':[[y,n] for y,n in sorted(v.items())]} for c,v in sorted(self.cy.items())],
   'edges':[{'x':x,'c':list(c),'n':self.xn[(x,c)],'outcomes':[[y,n] for y,n in sorted(v.items())]} for (x,c),v in sorted(self.xy.items())],
   'nominal_parameters':{'U':self.A-1,'CTX_extra':len(self.cy)*(self.A-1),'EDGE_extra':len(self.xy)*(self.A-1)}}

def evaluate(model,evaluation):
 if not evaluation:raise ValueError('Nonempty evaluation examples required')
 predictions=[model.predict(e) for e in evaluation];n=len(predictions);known=sum(p['known_target'] for p in predictions)
 total={m:math.fsum(p['bits'][m] for p in predictions) for m in MODELS};knownbits={m:math.fsum(p['bits'][m] for p in predictions if p['known_target']) for m in MODELS}
 result={'boundaries':n,'known_boundaries':known,'unknown_boundaries':n-known,'unseen_control':sum(p['unseen_control'] for p in predictions),'unseen_edge_context':sum(p['unseen_edge_context'] for p in predictions),'unseen_ending':sum(p['unseen_ending'] for p in predictions),
 'bits':total,'bits_per_boundary':{m:total[m]/n for m in MODELS},'known_bits':knownbits,'known_bits_per_boundary':{m:knownbits[m]/known if known else None for m in MODELS}}
 result['gain']={a+'_minus_'+b:(total[a]-total[b])/n for a,b in [('U','CTX'),('U','EDGE'),('CTX','EDGE')]};result['known_gain']={a+'_minus_'+b:(knownbits[a]-knownbits[b])/known if known else None for a,b in [('U','CTX'),('U','EDGE'),('CTX','EDGE')]}
 return result,predictions

def historical_folds(group_ids):
 order=sorted(set(group_ids),key=lambda g:hashlib.sha256(('E017-historical-fold-v1|'+g).encode()).hexdigest());return {g:i%5 for i,g in enumerate(order)}

def fold_support(pool,folds):
 rows=[]
 for fold in range(5):
  fit=[i for i,w in enumerate(pool) if folds[w['group_id']]!=fold];test=[i for i,w in enumerate(pool) if folds[w['group_id']]==fold];fg=len({pool[i]['group_id'] for i in fit});tg=len({pool[i]['group_id'] for i in test})
  rows.append({'fold':fold,'fitting_windows':len(fit),'evaluation_windows':len(test),'fitting_groups':fg,'evaluation_groups':tg,'pass':len(fit)>=512 and len(test)>=64 and fg>=4 and tg>=2})
 return {'pass':all(x['pass'] for x in rows),'folds':rows}

def draws(pool,folds,fingerprint,fold,rep):
 fitting=[i for i,w in enumerate(pool) if folds[w['group_id']]!=fold];evaluation=[i for i,w in enumerate(pool) if folds[w['group_id']]==fold]
 picked=seeded('E017-fit-v1',fingerprint,fold,rep).sample(fitting,512);test=sorted(seeded('E017-eval-v1',fingerprint,fold,rep).sample(evaluation,64))
 return {'fold':fold,'repetition':rep,'fitting_128':sorted(picked[:128]),'fitting_512':sorted(picked),'evaluation':test}

def synthetic(k,eta,rep):
 if k not in range(2,63) or not 0<=eta<=1:raise ValueError('Unsupported synthetic parameters')
 alphabet=list('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'[:k]);rng=seeded('E017-synthetic-v1',k,eta,rep);windows=[]
 for wi in range(576):
  window=[]
  for j in range(4):
   first=window[-1][-1] if j and rng.random()<eta else rng.choice(alphabet)
   window.append([first,*[rng.choice(alphabet) for _ in range(3)]])
  windows.append(window)
 return windows[:512],windows[512:]

def population_mi(k,eta):
 p=eta+(1-eta)/k;q=(1-eta)/k;return math.log2(k)+(p*math.log2(p) if p else 0)+((k-1)*q*math.log2(q) if q else 0)
