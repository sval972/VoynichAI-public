"""Exact literal-token pair expectations under fixed geometry donor allocation."""
from collections import defaultdict,Counter
from fractions import Fraction
import itertools,random

def checked_rows(rows):
 rows=list(rows)
 if not 1<=len(rows)<=100000:raise ValueError('Bounded nonempty slots required')
 out=[];lines={};closed=set();previous=None
 for z in rows:
  page=z['page'];line=z['locus_id'];i=z['token_index'];word=z['token']
  if not isinstance(page,str) or not 1<=len(page)<=64 or not isinstance(line,str) or not 1<=len(line)<=128 or line.split('.',1)[0]!=page or type(i) is not int or i<0 or not isinstance(word,str) or not 1<=len(word)<=256:raise ValueError('Literal bounded geometry required')
  if line!=previous:
   if previous is not None:closed.add(previous)
   if line in closed or i!=0:raise ValueError('Contiguous lines starting index0 required')
   lines[line]=[]
  if i!=len(lines[line]) or i>=512:raise ValueError('Contiguous index and bounded512line required')
  out.append(dict(page=page,locus_id=line,token_index=i,token=word,length=len(word)));lines[line].append(len(out)-1);previous=line
 if sum(len(a)*(len(a)-1)//2 for a in lines.values())>2000000:raise ValueError('Bounded pair budget required')
 for indices in lines.values():
  for j,i in enumerate(indices):out[i]['role']='single' if len(indices)==1 else 'first' if j==0 else 'last' if j==len(indices)-1 else 'interior'
 return out

def buckets(rows,scope):
 if scope not in ('page','line'):raise ValueError('Named page/line scope required')
 out=defaultdict(list)
 for i,z in enumerate(rows):out[(z['page'] if scope=='page' else z['locus_id'],z['length'],z['role'])].append(i)
 return dict(out)

def lines_of(rows):
 out=defaultdict(list)
 for i,z in enumerate(rows):out[z['locus_id']].append(i)
 return list(out.values())

def counts(rows,indices=None):
 donor=list(range(len(rows))) if indices is None else list(indices)
 if len(donor)!=len(rows) or any(type(i) is not int for i in donor) or sorted(donor)!=list(range(len(rows))):raise ValueError('Full occurrence permutation required')
 words=[rows[i]['token'] for i in donor];all_pairs=0;adjacent=0;support=0
 for line in lines_of(rows):
  c=Counter(words[i] for i in line);all_pairs+=sum(n*(n-1)//2 for n in c.values());adjacent+=sum(words[a]==words[b] for a,b in zip(line,line[1:]));support+=max(0,len(line)-1)
 return dict(all_pairs=all_pairs,adjacent=adjacent,adjacent_slots=support,all_pair_slots=sum(len(a)*(len(a)-1)//2 for a in lines_of(rows)))

def expected_counts(rows,scope):
 B=buckets(rows,scope);where={i:k for k,indices in B.items() for i in indices};population={k:Counter(rows[i]['token'] for i in indices) for k,indices in B.items()};memo={}
 def probability(i,j):
  a,b=where[i],where[j];key=tuple(sorted((a,b)))
  if key not in memo:
   A=population[a];C=population[b];N=len(B[a]);M=len(B[b])
   memo[key]=Fraction(sum(n*(n-1) for n in A.values()),N*(N-1)) if a==b else Fraction(sum(n*C[w] for w,n in A.items()),N*M)
  return memo[key]
 totals={k:Fraction(0) for k in ('all_pairs','adjacent')}
 for line in lines_of(rows):
  for i,j in itertools.combinations(line,2):totals['all_pairs']+=probability(i,j)
  for i,j in zip(line,line[1:]):totals['adjacent']+=probability(i,j)
 return {k:dict(numerator=v.numerator,denominator=v.denominator,value=float(v)) for k,v in totals.items()}

def allocated_indices(rows,scope,rng):
 indices=list(range(len(rows)))
 for positions in buckets(rows,scope).values():
  donors=positions.copy();rng.shuffle(donors)
  for i,j in zip(positions,donors):indices[i]=j
 return indices

def exact_deviation_extreme(value,observed,mean):
 n,d=mean['numerator'],mean['denominator'];return abs(value*d-n)>=abs(observed*d-n)
