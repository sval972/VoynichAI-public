"""Independent control replay and backwards path/count probability reference."""
from fractions import Fraction as F
from collections import Counter,defaultdict
from functools import lru_cache
from math import lcm
import random
from tools.E338_causal_mechanism_spec import *

def choose(rng,row):
 d=1
 for q in row.values():d=lcm(d,q.denominator if isinstance(q,F) else 1)
 x=rng.randrange(d);remaining=x
 for event,q in row.items():
  n=int(q*d)
  if remaining<n:return event,dict(denominator=d,draw=x,event=event)
  remaining-=n
 raise AssertionError('invalid row')

def charword(rng,first=None):
 out=[];trace=[]
 for i in range(MAX_ACTIONS):
  c,t=choose(rng,first if i==0 and first is not None else RAW_ROW);trace.append(t)
  if c=='$':return ''.join(out),trace
  out.append(c);assert len(out)<=MAX_WORD_LENGTH
 raise AssertionError('registered action limit')

def editword(rng,previous):
 i=0;out=[];trace=[]
 for step in range(MAX_ACTIONS):
  pos='END' if i==len(previous) else 'INTERIOR';a,t=choose(rng,EDIT_ROWS[pos]);event=dict(input_position=i,output_position=len(out),position=pos,action_draw=t)
  if a=='STOP':trace.append(event);return ''.join(out),trace
  if a in ('SUBSTITUTE','INSERT'):c,et=choose(rng,EMISSION_ROWS[a]);event['emission_draw']=et;out.append(c)
  if a=='COPY':out.append(previous[i])
  if a in ('DELETE','COPY','SUBSTITUTE'):i+=1
  assert len(out)<=MAX_WORD_LENGTH;trace.append(event)
 raise AssertionError('registered edit limit')

def replay(role,seed):
 rng=random.Random(seed);previous,trace=charword(rng);initial=dict(word=previous,trace=trace);pairs=[];events=[]
 for i in range(TRAIN_PAIRS+RESERVED_PAIRS):
  cd=None;c='RAW' if role=='IID' else 'ENDING'
  if role=='FULL_WORD_EDIT':c,cd=choose(rng,{'ENDING':1-TRUE_EDIT_WEIGHT,'EDIT':TRUE_EDIT_WEIGHT})
  target,trace=editword(rng,previous) if c=='EDIT' else charword(rng,ENDING_ROWS.get(previous[-1]) if c=='ENDING' and previous else None)
  pairs.append(dict(pair_index=i,phase='FIT' if i<TRAIN_PAIRS else 'RESERVED',previous=previous,target=target));events.append(dict(pair_index=i,component=c,component_draw=cd,trace=trace));previous=target
 return initial,pairs,events

def alignment(previous,target):
 # Independent suffix recursion and lexicographically ordered optimal paths.
 n=len(previous);m=len(target);order={'COPY':0,'DELETE':1,'INSERT':2,'SUBSTITUTE':3}
 @lru_cache(None)
 def solve(i,j):
  if i==n and j==m:return 0,1,()
  options=[]
  if i<n and j<m and previous[i]==target[j]:options.append(('COPY',i+1,j+1,0,target[j]))
  if i<n:options.append(('DELETE',i+1,j,1,None))
  if j<m:options.append(('INSERT',i,j+1,1,target[j]))
  if i<n and j<m:options.append(('SUBSTITUTE',i+1,j+1,1,target[j]))
  candidates=[]
  for a,ni,nj,c,char in options:
   cost,count,path=solve(ni,nj);candidates.append((cost+c,count,(dict(action=a,input_position=i,output_position=j,character=char),)+path))
  best=min(c[0] for c in candidates);selected=[r for r in candidates if r[0]==best];chosen=min(selected,key=lambda r:tuple(order[e['action']] for e in r[2]))
  return best,sum(r[1] for r in selected),chosen[2]
 cost,count,path=solve(0,0);return dict(distance=cost,optimal_alignment_count=count,path=path+(dict(action='STOP',input_position=n,output_position=m,character=None),),tie_order=('COPY','DELETE','INSERT','SUBSTITUTE'),forced_full_input_consumption_before_fitting_STOP=True)

def fit_reference(pairs):
 m=dict(ac=defaultdict(Counter),ec=defaultdict(Counter),first=defaultdict(Counter),c0=Counter(),c1=defaultdict(Counter),c2=defaultdict(Counter),alignments=[],pairs=pairs,pool=Counter(p for p,t in pairs),edit_cache={},source_cache={})
 for previous,target in pairs:
  aligned=alignment(previous,target);m['alignments'].append(dict(previous=previous,target=target,alignment=aligned))
  for e in aligned['path']:
   pos='END' if e['input_position']==len(previous) else 'INTERIOR';a=e['action'];m['ac'][pos][a]+=1
   if a in ('INSERT','SUBSTITUTE'):m['ec'][a][e['character']]+=1
  if previous:m['first'][previous[-1]][target[0] if target else '$']+=1
  pad='^^'+target+'$'
  for i in range(2,len(pad)):m['c0'][pad[i]]+=1;m['c1'][pad[i-1]][pad[i]]+=1;m['c2'][pad[i-2:i]][pad[i]]+=1
 return m

def snapshot(m):
 return dict(fit_pairs=m['pairs'],alignments=m['alignments'],action_counts={k:dict(sorted(v.items())) for k,v in sorted(m['ac'].items())},emission_counts={k:dict(sorted(v.items())) for k,v in sorted(m['ec'].items())},ending_first_counts={k:dict(sorted(v.items())) for k,v in sorted(m['first'].items())},source_counts2=[dict(role='OTHER',context=c,counts=dict(sorted(v.items()))) for c,v in sorted(m['c2'].items())],source_counts1=[dict(role='OTHER',previous=c,counts=dict(sorted(v.items()))) for c,v in sorted(m['c1'].items())],source_counts0=[dict(role='OTHER',counts=dict(sorted(m['c0'].items())))],source_character_EOS_events=sum(m['c0'].values()),pool_word_frequencies=dict(sorted(m['pool'].items())))

def raw_next(m,context,c):
 v=m['c0'];p=(v.get(c,0)+F(1,10))/(sum(v.values())+3*F(1,10));v=m['c1'].get(context[-1],{});p=(v.get(c,0)+20*p)/(sum(v.values())+20);v=m['c2'].get(context,{});return (v.get(c,0)+20*p)/(sum(v.values())+20)

def source_word(m,previous,target,ending):
 key=previous[-1:] if ending else None,target
 if key in m['source_cache']:return m['source_cache'][key]
 out=F(1);pad='^^'+target+'$'
 for i in range(2,len(pad)):
  c=pad[i];q=raw_next(m,pad[i-2:i],c)
  if ending and i==2 and previous:v=m['first'].get(previous[-1],{});q=(v.get(c,0)+ENDING_STRENGTH*q)/(sum(v.values())+ENDING_STRENGTH)
  out*=q
 m['source_cache'][key]=out;return out

def edit_word(m,previous,target):
 key=previous,target
 if key in m['edit_cache']:return m['edit_cache'][key]
 n=len(previous);k=len(target)
 def action(pos,a):
  v=m['ac'].get(pos,{});size=2 if pos=='END' else 5;return (v.get(a,0)+ACTION_ALPHA)/(sum(v.values())+size*ACTION_ALPHA)
 def emission(a,c):v=m['ec'].get(a,{});return (v.get(c,0)+EMISSION_ALPHA)/(sum(v.values())+2*EMISSION_ALPHA)
 @lru_cache(None)
 def suffix(i,j):
  pos='END' if i==n else 'INTERIOR';total=action(pos,'STOP') if j==k else F()
  if i<n:total+=action(pos,'DELETE')*suffix(i+1,j)
  if j<k:
   c=target[j];total+=action(pos,'INSERT')*emission('INSERT',c)*suffix(i,j+1)
   if i<n:
    total+=action(pos,'SUBSTITUTE')*emission('SUBSTITUTE',c)*suffix(i+1,j+1)
    if previous[i]==c:total+=action(pos,'COPY')*suffix(i+1,j+1)
  return total
 out=suffix(0,0);m['edit_cache'][key]=out;return out

def probabilities(m,previous,target):
 relevant={p:n for p,n in sorted(m['pool'].items()) if len(p)==len(previous) and p[-1:]==previous[-1:]};N=sum(relevant.values())
 support=dict(previous_length=len(previous),previous_ending=previous[-1] if previous else '$',matched=bool(N),branch='MATCHED' if N else 'BOTH_ENDING_FALLBACK',pool_occurrences=N,pool_distinct_words=len(relevant),previous_in_training_pool=previous in m['pool'],word_frequencies=relevant)
 ending=source_word(m,previous,target,True);edit=edit_word(m,previous,target);local=pool=ending
 if N:
  averaged=sum((F(n,N)*edit_word(m,p,target) for p,n in relevant.items()),F());local=(1-FITTED_EDIT_WEIGHT)*ending+FITTED_EDIT_WEIGHT*edit;pool=(1-FITTED_EDIT_WEIGHT)*ending+FITTED_EDIT_WEIGHT*averaged
 return support,dict(RAW=source_word(m,previous,target,False),ENDING=ending,EDIT=edit,LOCAL=local,POOL=pool)
