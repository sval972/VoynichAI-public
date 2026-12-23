"""E046 nonempty-word density and separate mass-preserving tail models."""
from collections import Counter,defaultdict
import math,hashlib,json
from src.statistics.terminal_correspondences import transform
ALPHABET=tuple('abcdefghijklmnopqrstuvxyz');EOS='$';START='^'
RELATIONS={'RM':('r','m'),'LM':('l','m'),'IIN_M':('iin','m')}
MODELS=('Q',)+tuple(r+'_'+c for r in RELATIONS for c in ['GLOBAL','LINE'])

def logsum2(a,b):
 top=max(a,b)
 return top+math.log2(2**(a-top)+2**(b-top))

class TerminatingWords:
 def __init__(self,tokens,alphabet=ALPHABET,alpha=.5,strength=20):
  self.alphabet=tuple(alphabet);self.symbols=self.alphabet+(EOS,);self.alpha=alpha;self.strength=strength
  if not self.alphabet or len(set(self.alphabet))!=len(self.alphabet) or {EOS,START}&set(self.alphabet) or alpha<=0 or strength<=0:raise ValueError('Invalid alphabet/smoothing')
  words=list(tokens)
  if not words or any(not w or not set(w)<=set(self.alphabet) for w in words):raise ValueError('Unsupported/empty fitting word')
  self.u=Counter();self.m1=defaultdict(Counter);self.m2=defaultdict(Counter);self.vocabulary=set(words);self.tokens=len(words);self.cache={};self.word_cache={}
  for word in words:
   for i,c in enumerate(word+EOS):
    context=(START+START+word[:i])[-2:];self.u[c]+=1;self.m1[context[-1]][c]+=1;self.m2[context][c]+=1
 def distribution(self,context):
  if len(context)!=2 or not set(context)<=set(self.alphabet)|{START}:raise ValueError('Invalid context')
  if context in self.cache:return self.cache[context]
  u=[(self.u[c]+self.alpha)/(sum(self.u.values())+len(self.symbols)*self.alpha) for c in self.symbols];one=self.m1.get(context[-1],{});p1=[(one.get(c,0)+self.strength*p)/(sum(one.values())+self.strength) for c,p in zip(self.symbols,u)];two=self.m2.get(context,{});p=[(two.get(c,0)+self.strength*q)/(sum(two.values())+self.strength) for c,q in zip(self.symbols,p1)]
  if context==START+START:
   denom=math.fsum(p[:-1]);p=[q/denom for q in p[:-1]]+[0.]
  assert math.isclose(math.fsum(p),1,abs_tol=1e-12) and all(q>0 for q in (p[:-1] if context==START+START else p));self.cache[context]=tuple(p);return self.cache[context]
 def score(self,word):
  if not word or not set(word)<=set(self.alphabet):raise ValueError('Unsupported/empty scoring word')
  if word not in self.word_cache:
   probabilities=[self.distribution((START+START+word[:i])[-2:])[self.symbols.index(c)] for i,c in enumerate(word+EOS)];self.word_cache[word]=(-math.fsum(math.log2(p) for p in probabilities),probabilities)
  return self.word_cache[word]
 def snapshot(self):
  contexts=[START+c for c in self.alphabet]+[a+b for a in self.alphabet for b in self.alphabet]
  return dict(alphabet=list(self.alphabet),eos=EOS,start=START,alpha=self.alpha,strength=self.strength,unigram=dict(self.u),m1=[dict(context=k,counts=dict(v)) for k,v in sorted(self.m1.items())],m2=[dict(context=k,counts=dict(v)) for k,v in sorted(self.m2.items())],fitting_tokens=self.tokens,vocabulary_types=len(self.vocabulary),vocabulary_sha256=hashlib.sha256(json.dumps(sorted(self.vocabulary),separators=(',',':')).encode()).hexdigest(),minimum_noninitial_eos_probability=min(self.distribution(k)[-1] for k in contexts),context_rows_including_backoff=1+len(self.m1)+len(self.m2),nominal_parameter_upper_bound=(1+len(self.m1)+len(self.m2))*(len(self.symbols)-1))

def pair_info(word,role,relation,mapping,panel):
 if role not in ['first','interior','last'] or panel not in ['ALL_EVA','STA_BOUNDARY']:raise ValueError('Invalid role/panel')
 tails=RELATIONS[relation];matches=[i for i,t in enumerate(tails) if word.endswith(t)];assert len(matches)<=1
 if not matches:return dict(affected=False,reason='not_endpoint')
 side=matches[0];base=word[:-len(tails[side])];tr=transform(base,tails,mapping);words=[v['hypothetical_token'] for v in tr['variants']];reason='empty_base' if not base else 'first_position' if role=='first' else 'canonical_boundary' if panel=='STA_BOUNDARY' and not tr['boundary_compatible'] else None
 return dict(affected=reason is None,reason=reason,side='AB'[side],base=base,words=words,boundary_compatible=tr['boundary_compatible'])

class TailChoices:
 def __init__(self,rows,relation):
  self.g=Counter(A=0,B=0);self.roles={k:Counter(A=0,B=0) for k in ['interior','last']};self.bases=set()
  for row in rows:
   e=row['families'][relation]
   if not e['affected']:continue
   self.g[e['side']]+=1;self.roles[row['line_role']][e['side']]+=1;self.bases.add(e['base'])
 def q(self,role):
  if role not in self.roles:raise ValueError('Choice requires nonfirst role')
  g=(self.g['B']+.5)/(sum(self.g.values())+1);c=self.roles[role];return dict(GLOBAL=g,LINE=(c['B']+20*g)/(sum(c.values())+20))
 def snapshot(self):return dict(global_counts=dict(self.g),role_counts={k:dict(v) for k,v in self.roles.items()},fitting_bases=sorted(self.bases),probability_rows=dict(GLOBAL=1,LINE=3),choice_smoothing=dict(global_alpha=.5,role_strength=20))

def score_word(row,model,choices):
 original,probs=model.score(row['token']);losses={k:original for k in MODELS};pairs={}
 for relation,info in row['families'].items():
  if not info['affected']:continue
  qa,qb=[-model.score(w)[0] for w in info['words']];mass=logsum2(qa,qb);q=choices[relation].q(row['line_role']);pi={k:p if info['side']=='B' else 1-p for k,p in q.items()}
  for kind,p in pi.items():losses[relation+'_'+kind]=-mass-math.log2(p)
  pairs[relation]=dict(log2_Q_A=qa,log2_Q_B=qb,log2_pair_mass=mass,q_B=q,actual_choice=pi,seen_base=info['base'] in choices[relation].bases)
 return dict(row,baseline_probabilities_including_eos=probs,losses=losses,pair_probabilities=pairs,seen_original_word=row['token'] in model.vocabulary)

def summarize(rows):
 grouped=defaultdict(list)
 for r in rows:grouped[r['folio_group']].append(r)
 folios=[]
 for group,rr in sorted(grouped.items()):
  chars=sum(len(r['token']) for r in rr);bits={k:math.fsum(r['losses'][k] for r in rr) for k in MODELS};folios.append(dict(folio_group=group,fold=rr[0]['fold'],tokens=len(rr),characters=chars,bits=bits,bpc={k:b/chars for k,b in bits.items()}))
 chars=sum(x['characters'] for x in folios);means={k:math.fsum(f['bpc'][k] for f in folios)/len(folios) for k in MODELS};folds={str(i):{k:math.fsum(f['bpc'][k] for f in folios if f['fold']==i)/sum(f['fold']==i for f in folios) for k in MODELS} for i in range(5)};contrasts={}
 for rel in RELATIONS:
  for a,b in [('Q',rel+'_GLOBAL'),('Q',rel+'_LINE'),(rel+'_GLOBAL',rel+'_LINE')]:
   subsets={}
   for kind in ['affected','unaffected','first','seen_base','unseen_base','seen_word','unseen_word']:
    selected=[r for r in rows if (r['families'][rel]['affected'] if kind=='affected' else not r['families'][rel]['affected'] if kind=='unaffected' else r['line_role']=='first' if kind=='first' else r['families'][rel]['affected'] and r['pair_probabilities'][rel]['seen_base']==(kind=='seen_base') if kind in ['seen_base','unseen_base'] else r['seen_original_word']==(kind=='seen_word'))];subsets[kind]=dict(tokens=len(selected),saved_bits=math.fsum(r['losses'][a]-r['losses'][b] for r in selected))
   per=[dict(folio_group=f['folio_group'],saved_bits=f['bits'][a]-f['bits'][b]) for f in folios];denom=math.fsum(abs(f['saved_bits']) for f in per);contrasts[a+'->'+b]=dict(mean_folio_gain=means[a]-means[b],positive_folds=sum(f[a]>f[b] for f in folds.values()),negative_folds=[int(i) for i,f in folds.items() if f[a]<f[b]],negative_folios=[f['folio_group'] for f in folios if f['bpc'][a]<f['bpc'][b]],per_folio_saved_bits=per,largest_absolute_folio_share=max(abs(f['saved_bits']) for f in per)/denom if denom else None,subsets=subsets)
 cross={a+'_LINE->'+b+'_LINE':means[a+'_LINE']-means[b+'_LINE'] for a,b in [('RM','LM'),('RM','IIN_M'),('LM','IIN_M')]}
 return dict(tokens=len(rows),characters=chars,loci=len({r['locus_id'] for r in rows}),folios=folios,folio_count=len(folios),mean_folio_bpc=means,total_bits={k:math.fsum(f['bits'][k] for f in folios) for k in MODELS},weighted_bpc={k:math.fsum(f['bits'][k] for f in folios)/chars for k in MODELS},bits_per_token={k:math.fsum(f['bits'][k] for f in folios)/len(rows) for k in MODELS},fold_mean_folio_bpc=folds,contrasts=contrasts,cross_family_LINE_mean_differences=cross)
