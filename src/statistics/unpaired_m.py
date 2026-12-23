"""E047 partner-free category density with exact finite-state normalization."""
import math
from collections import Counter
import numpy as np
from src.statistics.word_termination import ALPHABET,MODELS as PREVIOUS
MODELS=PREVIOUS+('M_GLOBAL','M_LINE')
class FrozenQ:
 def __init__(self,snapshot):
  s=snapshot['baseline'] if 'baseline' in snapshot else snapshot;assert s['eos']=='$' and s['start']=='^';self.alphabet=tuple(s['alphabet']);self.symbols=self.alphabet+('$',);self.u=s['unigram'];self.one={x['context']:x['counts'] for x in s['m1']};self.two={x['context']:x['counts'] for x in s['m2']};self.alpha=s['alpha'];self.strength=s['strength'];self.cache={}
 def distribution(self,ctx):
  if ctx not in self.cache:
   u=[(self.u.get(c,0)+self.alpha)/(sum(self.u.values())+len(self.symbols)*self.alpha) for c in self.symbols];one=self.one.get(ctx[-1],{});p=[(one.get(c,0)+self.strength*b)/(sum(one.values())+self.strength) for c,b in zip(self.symbols,u)];two=self.two.get(ctx,{});p=[(two.get(c,0)+self.strength*b)/(sum(two.values())+self.strength) for c,b in zip(self.symbols,p)]
   if ctx=='^^':
    z=math.fsum(p[:-1]);p=[v/z for v in p[:-1]]+[0.]
   assert math.isclose(math.fsum(p),1,abs_tol=1e-12);self.cache[ctx]=p
  return self.cache[ctx]
 def score(self,w):
  if not w or not set(w)<=set(self.alphabet):raise ValueError('Unsupported/empty word')
  probs=[self.distribution(('^^'+w[:i])[-2:])[self.symbols.index(c)] for i,c in enumerate(w+'$')];return -math.fsum(math.log2(p) for p in probs),probs

def solve_mass(q,target='m'):
 alphabet=list(q.alphabet);n=len(alphabet)
 if target not in alphabet:raise ValueError('Target absent from alphabet')
 states=[a+b for a in alphabet for b in alphabet];table=np.asarray([q.distribution(s) for s in states],dtype=np.float64);first=np.asarray(q.distribution('^^'),dtype=np.float64);one=np.asarray([q.distribution('^'+a) for a in alphabet],dtype=np.float64)
 if table.shape!=(n*n,n+1) or not np.all(np.isfinite(table)) or np.min(table)<0 or np.min(table[:,-1])<=0 or np.max(abs(table.sum(axis=1)-1))>1e-12:raise ValueError('Invalid absorbing probability rows')
 if abs(first.sum()-1)>1e-12 or first[-1]!=0 or np.min(first)<0 or np.max(abs(one.sum(axis=1)-1))>1e-12 or np.min(one)<0:raise ValueError('Invalid initial rows')
 t=np.zeros((n*n,n*n),dtype=np.float64)
 for i,state in enumerate(states):
  b=alphabet.index(state[-1]);t[i,b*n:b*n+n]=table[i,:-1]
 d=table[:,-1]*np.asarray([s[-1]==target for s in states]);a=np.eye(n*n)-t;h=np.linalg.solve(a,d);res=float(np.max(abs(a@h-d)));eps=float(np.min(table[:,-1]));bound=res/eps;mass2=(first[:-1,None]*one[:,:-1]).ravel();z=float(mass2@h)
 if not (0<z<1) or np.min(h)<-1e-12 or np.max(h)>1+1e-12 or res>1e-12 or bound>1e-10:raise ArithmeticError('Absorbing solve outside registered accuracy bounds')
 return dict(alphabet=alphabet,states=states,transition_rows=table.tolist(),first_distribution=first.tolist(),one_character_rows=one.tolist(),h=h.tolist(),target=target,category_mass=z,one_character_word_mass=float(first[:-1]@one[:,-1]),two_character_prefix_mass=float(mass2.sum()),residual_infinity=res,minimum_internal_eos=eps,solution_error_bound=bound,row_sum_max_error=float(np.max(abs(table.sum(axis=1)-1))))

def category(w):
 if not isinstance(w,str) or not w:raise ValueError('Nonempty word required')
 return 'M' if len(w)>=2 and w.endswith('m') else 'O'
class CategoryChoices:
 def __init__(self,rows):
  self.g=Counter(M=0,O=0);self.roles={r:Counter(M=0,O=0) for r in ['interior','last']}
  for r in rows:
   if r.get('split','train')!='train':raise ValueError('Nontraining row')
   if r['line_role']=='first':continue
   if r['line_role'] not in self.roles:raise ValueError('Invalid role')
   c=category(r['token']);self.g[c]+=1;self.roles[r['line_role']][c]+=1
 def probs(self,role):
  c=self.roles[role];p=(self.g['M']+.5)/(sum(self.g.values())+1);return dict(GLOBAL=p,LINE=(c['M']+20*p)/(sum(c.values())+20))
 def snapshot(self):return dict(global_counts=dict(self.g),role_counts={k:dict(v) for k,v in self.roles.items()},probability_rows=dict(GLOBAL=1,LINE=3),smoothing=dict(global_alpha=.5,role_strength=20))
def rescore(row,z,choices):
 if not 0<z<1:raise ValueError('Invalid category normalizer')
 group=category(row['token']);losses=dict(row['losses']);q=None;pi=None;normalizer=z if group=='M' else 1-z
 if row['line_role']=='first':losses.update(M_GLOBAL=losses['Q'],M_LINE=losses['Q'])
 else:
  q=choices.probs(row['line_role']);pi={k:p if group=='M' else 1-p for k,p in q.items()}
  for k,p in pi.items():losses['M_'+k]=losses['Q']-math.log2(p)+math.log2(normalizer)
 return dict(id=row['id'],source=row['source'],fold=row['fold'],folio_group=row['folio_group'],locus_id=row['locus_id'],token_index=row['token_index'],token=row['token'],line_role=row['line_role'],category=group,normalizer=normalizer,q_M=q,actual_choice=pi,losses=losses)

def summarize(rows):
 groups={g:[r for r in rows if r['folio_group']==g] for g in sorted({r['folio_group'] for r in rows})};folios=[]
 for g,rr in groups.items():
  nc=sum(len(r['token']) for r in rr);bits={k:math.fsum(r['losses'][k] for r in rr) for k in MODELS};folios.append(dict(folio_group=g,fold=rr[0]['fold'],tokens=len(rr),characters=nc,bits=bits,bpc={k:b/nc for k,b in bits.items()}))
 means={k:math.fsum(f['bpc'][k] for f in folios)/len(folios) for k in MODELS};folds={str(i):{k:math.fsum(f['bpc'][k] for f in folios if f['fold']==i)/sum(f['fold']==i for f in folios) for k in MODELS} for i in range(5)};pairs=[('Q','M_GLOBAL'),('Q','M_LINE'),('M_GLOBAL','M_LINE')]+[(r+'_'+k,'M_LINE') for r in ['RM','LM','IIN_M'] for k in ['GLOBAL','LINE']]+[(r+'_GLOBAL','M_GLOBAL') for r in ['RM','LM','IIN_M']];contrasts={}
 for a,b in pairs:
  subsets={}
  for kind in ['first','M_nonfirst','O_nonfirst']:
   rr=[r for r in rows if (r['line_role']=='first' if kind=='first' else r['line_role']!='first' and r['category']==kind[0])];subsets[kind]=dict(tokens=len(rr),saved_bits=math.fsum(r['losses'][a]-r['losses'][b] for r in rr))
  contrasts[a+'->'+b]=dict(mean_folio_gain=means[a]-means[b],positive_folds=sum(f[a]>f[b] for f in folds.values()),negative_folds=[int(i) for i,f in folds.items() if f[a]<f[b]],negative_folios=[f['folio_group'] for f in folios if f['bpc'][a]<f['bpc'][b]],per_folio_saved_bits=[dict(folio_group=f['folio_group'],saved_bits=f['bits'][a]-f['bits'][b]) for f in folios],subsets=subsets)
 nc=sum(f['characters'] for f in folios);return dict(tokens=len(rows),characters=nc,folio_count=len(folios),folios=folios,mean_folio_bpc=means,weighted_bpc={k:math.fsum(f['bits'][k] for f in folios)/nc for k in MODELS},bits_per_token={k:math.fsum(f['bits'][k] for f in folios)/len(rows) for k in MODELS},fold_mean_folio_bpc=folds,contrasts=contrasts)
