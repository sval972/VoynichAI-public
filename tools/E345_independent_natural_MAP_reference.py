"""Independent general-alphabet MAP and exact backwards density helpers.

Uses new generic linear reference and frozen E339 ending-source reference.
No production imports. The Decimal equations share the qualified mathematics.
"""
from fractions import Fraction as F
from decimal import Decimal as D
from collections import Counter
from functools import lru_cache
from tools.E345_general_decimal_reference import posterior,rowsD
from tools.E339_independent_causal_reference import source_word
from tools.E345_natural_MAP_spec import ALPHABET
LABELS={'INTERIOR':('COPY','DELETE','SUBSTITUTE','INSERT','STOP'),'END':('INSERT','STOP'),'INSERT':tuple(ALPHABET),'SUBSTITUTE':tuple(ALPHABET)}
def heuristic_rows(model):
 rows={}
 for r,labels in LABELS.items():
  counts=model['ac'].get(r,{}) if r in ('INTERIOR','END') else model['ec'].get(r,{});alpha=F(1,2) if r in ('INTERIOR','END') else F(1,10);den=sum(counts.values())+len(labels)*alpha;rows[r]={k:(counts.get(k,0)+alpha)/den for k in labels}
 return rows
def project(numerical):
 rows={};receipt={}
 for r,values in numerical.items():
  raw={k:F(v) for k,v in values.items()};total=sum(raw.values(),F());rows[r]={k:v/total for k,v in raw.items()};receipt[r]=dict(numerical_values=values,raw_rational_values=raw,raw_row_sum=total,projected_over_raw_ratio=1/total);assert abs(1/total-1)<=F(1,10**12) and sum(rows[r].values(),F())==1 and all(v>0 for v in rows[r].values())
 return rows,receipt
def MAP_step_reference(numerical,pairs,weight,background_function):
 rows=rowsD(numerical);w=D(weight.numerator)/D(weight.denominator);counts={r:{k:D(0) for k in labels} for r,labels in LABELS.items()};objective=D(0)
 for (x,y),n in Counter(pairs).items():
  p=posterior(rows,x,y);b=background_function(x,y);bg=D(b.numerator)/D(b.denominator);mix=w*p['probability']+(1-w)*bg;rho=w*p['probability']/mix;objective+=n*mix.ln()
  for r,values in counts.items():
   for k in values:values[k]+=n*rho*p['counts'][r][k]
 for r,values in rows.items():objective+=(D('0.5') if r in ('INTERIOR','END') else D('0.1'))*sum((q.ln() for q in values.values()),D(0))
 updated={}
 for r,values in counts.items():
  a=D('0.5') if r in ('INTERIOR','END') else D('0.1');den=sum(values.values(),D(0))+len(values)*a;updated[r]={k:(v+a)/den for k,v in values.items()}
 return updated,objective
def word_evaluator(rows):
 @lru_cache(None)
 def word(x,y):
  n=len(x);m=len(y)
  @lru_cache(None)
  def suffix(i,j):
   r='END' if i==n else 'INTERIOR';a=rows[r];total=a['STOP'] if j==m else F()
   if i<n:total+=a['DELETE']*suffix(i+1,j)
   if j<m:
    c=y[j];total+=a['INSERT']*rows['INSERT'][c]*suffix(i,j+1)
    if i<n:
     total+=a['SUBSTITUTE']*rows['SUBSTITUTE'][c]*suffix(i+1,j+1)
     if x[i]==c:total+=a['COPY']*suffix(i+1,j+1)
   return total
  return suffix(0,0)
 return word
def evaluate(model,evaluators,x,y):
 relevant={p:n for p,n in sorted(model['pool'].items()) if len(p)==len(x) and p[-1:]==x[-1:]};N=sum(relevant.values());support=dict(previous_length=len(x),previous_ending=x[-1] if x else '$',matched=bool(N),branch='MATCHED' if N else 'BOTH_ENDING_FALLBACK',pool_occurrences=N,pool_distinct_words=len(relevant),previous_in_training_pool=x in model['pool'],word_frequencies=relevant);ending=source_word(model,x,y,True);probs=dict(RAW=source_word(model,x,y,False),ENDING=ending)
 for name,word in evaluators.items():
  edit=word(x,y);local=pool=ending
  if N:local=F(3,4)*ending+F(1,4)*edit;pool=F(3,4)*ending+F(1,4)*sum((F(n,N)*word(parent,y) for parent,n in relevant.items()),F())
  probs[name+'_EDIT']=edit;probs[name+'_LOCAL']=local;probs[name+'_POOL']=pool
 return support,probs
