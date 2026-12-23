"""Fixed E194 score features, complete matrices, base-ID tie decisions and gates."""
import math
from collections import Counter
import numpy as np
EPS=1e-12
METHODS=('ORIGINAL_PATTERN','ORIGINAL_FREQUENCY','LENGTH_ONLY')
VIEWS=('LITERAL_WS','LETTER_RUN_NFC_LOWER')

def feature_counts(words):
 pc=Counter();cc=Counter()
 for w in words:
  cc.update(w)
  if len(w)<=50:pc[','.join(map(str,sorted(Counter(w).values(),reverse=True)))]+=1
 P=sum(pc.values());C=sum(cc.values());pattern={k:v/P for k,v in pc.items()};length=Counter()
 for k,v in pattern.items():length[sum(map(int,k.split(','))) if k else 0]+=v
 return dict(pattern=pattern,frequency=[v/C for v in sorted(cc.values(),reverse=True)],length=dict(length),retained_pattern_tokens=P,long_excluded=sum(len(w)>50 for w in words))

def score_matrices(query,reference):
 result={}
 for method in METHODS:
  if method=='ORIGINAL_FREQUENCY':
   keys=list(range(max([len(z['frequency']) for z in query+reference],default=0)));a=np.array([[z['frequency'][k] if k<len(z['frequency']) else 0 for k in keys] for z in query],dtype=float);b=np.array([[z['frequency'][k] if k<len(z['frequency']) else 0 for k in keys] for z in reference],dtype=float)
  else:
   field='pattern' if method=='ORIGINAL_PATTERN' else 'length';keys=sorted(set().union(*(z[field].keys() for z in query+reference)));a=np.array([[z[field].get(k,0) for k in keys] for z in query],dtype=float);b=np.array([[z[field].get(k,0) for k in keys] for z in reference],dtype=float)
  bc=np.sqrt(a)@np.sqrt(b).T;d=np.full(bc.shape,np.inf);np.log(bc,out=d,where=bc>0);d[bc>0]*=-1;result[method]=d
 return result

def decide(values,names,base_ids,excluded_base_id=None):
 finite=[(i,float(v)) for i,v in enumerate(values) if math.isfinite(v) and base_ids[i]!=excluded_base_id]
 if not finite:return dict(scorable=False,minimum=None,nearest_documents=[],nearest_base_ids=[],prediction=None)
 low=min(v for i,v in finite);chosen=[i for i,v in finite if abs(v-low)<=EPS];groups=sorted(set(base_ids[i] for i in chosen));return dict(scorable=True,minimum=low,nearest_documents=[names[i] for i in chosen],nearest_base_ids=groups,prediction=groups[0] if len(groups)==1 else None)

def summarize(rows):
 eligible=[r for r in rows if not r['eligibility_reasons']];correct=sum(r['closed']['prediction']==r['truth'] for r in rows);known=max((r['closed']['minimum'] for r in eligible),default=None);absent=min((r['absent']['minimum'] for r in eligible),default=None);coverage=len(eligible)>=300;allcorrect=bool(eligible) and all(r['closed']['prediction']==r['truth'] for r in eligible);separation=known is not None and absent is not None and known+EPS<absent;gate=coverage and allcorrect and separation;groups=sorted(set(r['truth'] for r in rows));macro=sum(sum(r['closed']['prediction']==g for r in rows if r['truth']==g)/sum(r['truth']==g for r in rows) for g in groups)/len(groups)
 return dict(nominal_queries=len(rows),scorable_queries=sum(r['closed']['scorable'] for r in rows),unique_correct_base_ID_queries=correct,nominal_accuracy=correct/len(rows),unique_correct_document_queries=sum(r['name'] in r['closed']['nearest_documents'] and len(r['closed']['nearest_documents'])==1 for r in rows),equal_base_ID_macro_accuracy=macro,eligible_queries=len(eligible),absence_conjuncts=dict(at_least300eligible=coverage,all_eligible_uniquely_correct=allcorrect,strict_known_absent_separation=separation),max_known_minimum=known,min_absent_minimum=absent,absence_gate_pass=gate,threshold=(known+absent)/2 if gate else None,nominal80percent_gate_pass=correct/len(rows)>=.8)
