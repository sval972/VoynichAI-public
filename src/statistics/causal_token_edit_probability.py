"""Proper conditional next-token densities in unchanged observed characters.

The conditioning input is an observed previous surface token, not plaintext.
Alignment fitting is a deterministic heuristic, not a physical writing-path
attribution. Word probabilities sum distinct edit paths and include stopping.
"""
from collections import Counter,defaultdict
from fractions import Fraction as F
from src.statistics.backoff_canonical_surface_probability import BackoffCanonicalSurfaceModel

ACTION_ORDER=('COPY','DELETE','INSERT','SUBSTITUTE')
INTERIOR=('COPY','DELETE','SUBSTITUTE','INSERT','STOP')
END=('INSERT','STOP')

class EditAnalysisLimit(RuntimeError):pass

def exact_positive(x):
 if isinstance(x,bool) or not isinstance(x,(int,F)) or x<=0:raise ValueError('exact positive parameter required')
 return F(x)

def alphabet_value(alphabet):
 if not isinstance(alphabet,str) or not alphabet or len(set(alphabet))!=len(alphabet) or any(c not in 'abcdefghijklmnopqrstuvwxyz' for c in alphabet):raise ValueError('distinct lowercase alphabet required')
 return ''.join(sorted(alphabet))

def validate_word(word,alphabet):
 if not isinstance(word,str) or len(word)>4096 or any(c not in alphabet for c in word):raise ValueError('bounded supported surface word required')

def validate_cells(rows,columns,limit):
 if isinstance(limit,bool) or not isinstance(limit,int) or limit<1:raise ValueError('positive integer cell limit required')
 if rows*columns>limit:raise EditAnalysisLimit('exact edit analysis cell limit')

def paired_records(records):
 try:records=tuple(records)
 except TypeError as exc:raise ValueError('iterable paired words required') from exc
 if not records or any(not isinstance(r,(tuple,list)) or len(r)!=2 for r in records):raise ValueError('nonempty two-word fitting pairs required')
 return tuple((r[0],r[1]) for r in records)

def minimum_alignment(previous,target,alphabet='abcdefghijklmnopqrstuvwxyz',max_cells=1_000_000):
 alphabet=alphabet_value(alphabet);validate_word(previous,alphabet);validate_word(target,alphabet);n=len(previous);m=len(target);validate_cells(n+1,m+1,max_cells)
 distance=[[0]*(m+1) for _ in range(n+1)];optimal_counts=[[1]*(m+1) for _ in range(n+1)]
 for i in range(n,-1,-1):
  for j in range(m,-1,-1):
   if i==n:distance[i][j]=m-j;continue
   if j==m:distance[i][j]=n-i;continue
   distance[i][j]=min((0 if previous[i]==target[j] else 1)+distance[i+1][j+1],1+distance[i+1][j],1+distance[i][j+1])
   optimal_counts[i][j]=sum(count for cost,count in (((0 if previous[i]==target[j] else 1)+distance[i+1][j+1],optimal_counts[i+1][j+1]),(1+distance[i+1][j],optimal_counts[i+1][j]),(1+distance[i][j+1],optimal_counts[i][j+1])) if cost==distance[i][j])
 i=j=0;path=[]
 while i<n or j<m:
  choices=[]
  if i<n and j<m and previous[i]==target[j]:choices.append(('COPY',i+1,j+1,0,target[j]))
  if i<n:choices.append(('DELETE',i+1,j,1,None))
  if j<m:choices.append(('INSERT',i,j+1,1,target[j]))
  if i<n and j<m:choices.append(('SUBSTITUTE',i+1,j+1,1,target[j]))
  choice=next(row for row in choices if row[3]+distance[row[1]][row[2]]==distance[i][j]);action,ni,nj,cost,char=choice;path.append(dict(action=action,input_position=i,output_position=j,character=char));i,j=ni,nj
 path.append(dict(action='STOP',input_position=n,output_position=m,character=None))
 return dict(distance=distance[0][0],optimal_alignment_count=optimal_counts[0][0],path=tuple(path),tie_order=ACTION_ORDER,forced_full_input_consumption_before_fitting_STOP=True)

class CausalTokenEditModel:
 def __init__(self,alphabet='abcdefghijklmnopqrstuvwxyz',action_alpha=F(1,2),emission_alpha=F(1,10)):
  self.alphabet=alphabet_value(alphabet);self.action_alpha=exact_positive(action_alpha);self.emission_alpha=exact_positive(emission_alpha);self.action_counts=defaultdict(Counter);self.emission_counts=defaultdict(Counter);self.alignments=();self.fitted=False
 def fit(self,records,max_cells=1_000_000):
  if self.fitted:raise ValueError('fit once')
  records=paired_records(records)
  alignments=[]
  for previous,target in records:
   aligned=minimum_alignment(previous,target,self.alphabet,max_cells);alignments.append(dict(previous=previous,target=target,alignment=aligned))
  for r in alignments:
   for event in r['alignment']['path']:
    position='END' if event['input_position']==len(r['previous']) else 'INTERIOR';action=event['action'];assert action in (END if position=='END' else INTERIOR);self.action_counts[position][action]+=1
    if action in ('INSERT','SUBSTITUTE'):self.emission_counts[action][event['character']]+=1
  self.alignments=tuple(alignments);self.fitted=True;return self
 def action_probability(self,position,action):
  if not self.fitted or position not in ('INTERIOR','END'):raise ValueError('valid fitted action context required')
  allowed=END if position=='END' else INTERIOR
  if action not in allowed:raise ValueError('action outside context')
  counts=self.action_counts.get(position,{});return (counts.get(action,0)+self.action_alpha)/(sum(counts.values())+len(allowed)*self.action_alpha)
 def emission_probability(self,action,character):
  if not self.fitted or action not in ('INSERT','SUBSTITUTE') or character not in self.alphabet:raise ValueError('valid fitted emission required')
  counts=self.emission_counts.get(action,{});return (counts.get(character,0)+self.emission_alpha)/(sum(counts.values())+len(self.alphabet)*self.emission_alpha)
 def stop_lower_bound(self):
  if not self.fitted:raise ValueError('fit required')
  return min(self.action_probability(position,'STOP') for position in ('INTERIOR','END'))
 def word_probability(self,previous,target,max_cells=1_000_000):
  if not self.fitted:raise ValueError('fit required')
  validate_word(previous,self.alphabet);validate_word(target,self.alphabet);n=len(previous);m=len(target);validate_cells(n+1,m+1,max_cells)
  grid=[[F() for _ in range(m+1)] for _ in range(n+1)];grid[0][0]=F(1);total=F()
  for i in range(n+1):
   position='END' if i==n else 'INTERIOR'
   for j in range(m+1):
    mass=grid[i][j]
    if j==m:total+=mass*self.action_probability(position,'STOP')
    if i<n:grid[i+1][j]+=mass*self.action_probability(position,'DELETE')
    if j<m:
     character=target[j];grid[i][j+1]+=mass*self.action_probability(position,'INSERT')*self.emission_probability('INSERT',character)
     if i<n:
      # COPY and equal-character SUBSTITUTE are distinct labelled paths.
      emitting=self.action_probability(position,'SUBSTITUTE')*self.emission_probability('SUBSTITUTE',character)
      if previous[i]==character:emitting+=self.action_probability(position,'COPY')
      grid[i+1][j+1]+=mass*emitting
  return total
 def next_emission_rows(self,previous,max_cells=1_000_000):
  if not self.fitted:raise ValueError('fit required')
  validate_word(previous,self.alphabet);n=len(previous);validate_cells(n+1,(n+1)*len(self.alphabet),max_cells);rows=[]
  for start in range(n+1):
   events=defaultdict(F);stop=F();deletions=F(1)
   for i in range(start,n+1):
    position='END' if i==n else 'INTERIOR';stop+=deletions*self.action_probability(position,'STOP')
    for c in self.alphabet:
     events[i,c]+=deletions*self.action_probability(position,'INSERT')*self.emission_probability('INSERT',c)
     if i<n:
      p=self.action_probability(position,'SUBSTITUTE')*self.emission_probability('SUBSTITUTE',c)
      if previous[i]==c:p+=self.action_probability(position,'COPY')
      events[i+1,c]+=deletions*p
    if i<n:deletions*=self.action_probability(position,'DELETE')
   assert stop+sum(events.values(),F())==1 and stop>=self.stop_lower_bound();rows.append(dict(stop=stop,emissions=dict(events)))
  return tuple(rows)
 def prefix_state_masses(self,previous,prefix,max_cells=1_000_000):
  validate_word(previous,self.alphabet);validate_word(prefix,self.alphabet);validate_cells(len(previous)+1,(len(previous)+1)*max(1,len(prefix))*len(self.alphabet),max_cells);rows=self.next_emission_rows(previous,max_cells);masses={0:F(1)}
  for c in prefix:
   new=defaultdict(F)
   for i,p in masses.items():
    for (j,char),q in rows[i]['emissions'].items():
     if char==c:new[j]+=p*q
   masses=dict(new)
  return masses
 def prefix_probability(self,previous,prefix,max_cells=1_000_000):return sum(self.prefix_state_masses(previous,prefix,max_cells).values(),F())

class EndingContextModel:
 def __init__(self,alphabet='abcdefghijklmnopqrstuvwxyz',strength=F(20)):
  self.alphabet=alphabet_value(alphabet);self.strength=exact_positive(strength);self.base=BackoffCanonicalSurfaceModel('RAW',raw_alphabet=self.alphabet);self.first_counts=defaultdict(Counter);self.fitted=False;self.pairs=()
 def fit(self,records):
  if self.fitted:raise ValueError('fit once')
  records=paired_records(records)
  for previous,target in records:validate_word(previous,self.alphabet);validate_word(target,self.alphabet)
  self.base.fit((target,'OTHER') for previous,target in records)
  for previous,target in records:
   if previous:self.first_counts[previous[-1]][target[0] if target else '$']+=1
  self.pairs=records;self.fitted=True;return self
 def first_probability(self,previous,character):
  if not self.fitted:raise ValueError('fit required')
  validate_word(previous,self.alphabet)
  if character not in self.alphabet+'$':raise ValueError('supported next event required')
  q=self.base.next_probability('OTHER','^^',character)
  if not previous:return q
  counts=self.first_counts.get(previous[-1],{});return (counts.get(character,0)+self.strength*q)/(sum(counts.values())+self.strength)
 def word_probability(self,previous,target):
  validate_word(target,self.alphabet)
  if not target:return self.first_probability(previous,'$')
  p=self.first_probability(previous,target[0]);context='^'+target[0]
  for c in target[1:]+'$':p*=self.base.next_probability('OTHER',context,c);context=(context+c)[-2:]
  return p
 def prefix_probability(self,previous,prefix):
  if not self.fitted:raise ValueError('fit required')
  validate_word(previous,self.alphabet);validate_word(prefix,self.alphabet)
  if not prefix:return F(1)
  p=self.first_probability(previous,prefix[0]);context='^'+prefix[0]
  for c in prefix[1:]:p*=self.base.next_probability('OTHER',context,c);context=(context+c)[-2:]
  return p
 def stop_lower_bound(self):
  if not self.fitted:raise ValueError('fit required')
  return self.strength/(len(self.pairs)+self.strength)*self.base.stop_probability_lower_bound()

def conditional_word_mixture(ending,edit,previous,target,weight=F(1,4)):
 if isinstance(weight,bool) or not isinstance(weight,(int,F)) or not 0<=weight<=1:raise ValueError('exact mixture weight required')
 if ending.alphabet!=edit.alphabet:raise ValueError('same surface alphabet required')
 return (1-weight)*ending.word_probability(previous,target)+weight*edit.word_probability(previous,target)
