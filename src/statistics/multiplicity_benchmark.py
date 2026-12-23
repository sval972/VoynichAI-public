"""E056 length-conditional multiplicity inference, exact fractions and rejection."""
from collections import Counter
from fractions import Fraction
LENGTHS=range(2,7)
PANELS={'PRIMARY':{'Arabic':'AR_LETTERS','English':'EN_LETTERS','Hebrew':'HE_FINAL','Latin':'LA_EXPANDED'},'FINAL_FOLDED':{'Arabic':'AR_LETTERS','English':'EN_LETTERS','Hebrew':'HE_FOLDED','Latin':'LA_EXPANDED'},'ABJAD':{'Arabic':'AR_LETTERS','English':'EN_ABJAD','Hebrew':'HE_FOLDED','Latin':'LA_ABJAD'},'LITERAL':{'Arabic':'AR_LETTERS','English':'EN_LETTERS','Hebrew':'HE_FINAL','Latin':'LA_LITERAL'}}
def fingerprint(words):
 lengths=Counter(map(len,words));hist={str(n):Counter() for n in LENGTHS}
 for w in words:
  if len(w) in LENGTHS:hist[str(len(w))][','.join(map(str,sorted(Counter(w).values(),reverse=True)))]+=1
 return dict(tokens=len(words),length_counts={str(n):v for n,v in sorted(lengths.items())},histograms={n:dict(sorted(h.items())) for n,h in hist.items()})
def supported(f,floor):return all(f['length_counts'].get(str(n),0)>=floor for n in LENGTHS)
def distance(a,b):
 result=Fraction(0)
 for n in LENGTHS:
  n=str(n);p,q=a['histograms'][n],b['histograms'][n];np,nq=sum(p.values()),sum(q.values())
  if not np or not nq:raise ValueError('Missing length support')
  result+=sum((abs(Fraction(p.get(k,0),np)-Fraction(q.get(k,0),nq)) for k in set(p)|set(q)),Fraction(0))/10
 return result
def infer(query,candidates):
 if not supported(query,5) or not all(supported(c,50) for c in candidates.values()):return dict(scorable=False,distances={},nearest=[],prediction=None,minimum=None)
 ds={name:distance(query,c) for name,c in candidates.items()};minimum=min(ds.values());nearest=sorted(k for k,v in ds.items() if v==minimum)
 return dict(scorable=True,distances={k:str(v) for k,v in sorted(ds.items())},nearest=nearest,prediction=nearest[0] if len(nearest)==1 else None,minimum=str(minimum))
def calibrate(rows):
 if len(rows)!=16 or not all(r['closed']['scorable'] and r['absent']['scorable'] for r in rows):return dict(pass_gate=False,reason='support_or_count_failure',threshold=None)
 if not all(r['closed']['prediction']==r['truth'] for r in rows):return dict(pass_gate=False,reason='closed_rank_failure',threshold=None)
 upper=max(Fraction(r['closed']['minimum']) for r in rows);lower=min(Fraction(r['absent']['minimum']) for r in rows)
 if upper>=lower:return dict(pass_gate=False,reason='no_strict_distance_separation',threshold=None,max_known=str(upper),min_absent=str(lower))
 return dict(pass_gate=True,reason='strict_calibration_separation',threshold=str((upper+lower)/2),max_known=str(upper),min_absent=str(lower))
def accepted(inference,threshold):return threshold is not None and inference['prediction'] is not None and Fraction(inference['minimum'])<=Fraction(threshold)
def summarize(rows,calibration):
 threshold=calibration['threshold'];n=len(rows);scorable=sum(r['closed']['scorable'] for r in rows);correct=sum(r['closed']['prediction']==r['truth'] for r in rows);ac=sum(accepted(r['closed'],threshold) and r['closed']['prediction']==r['truth'] for r in rows);aw=sum(accepted(r['closed'],threshold) and r['closed']['prediction']!=r['truth'] for r in rows);fa=sum(accepted(r['absent'],threshold) for r in rows)
 confusion=Counter((r['truth'],r['closed']['prediction'] or ('unscorable' if not r['closed']['scorable'] else 'tie')) for r in rows)
 return dict(queries=n,scorable=scorable,unique_correct=correct,accepted_correct=ac,accepted_wrong=aw,unaccepted=n-ac-aw,absent_false_accepts=fa,confusion=[dict(truth=a,predicted=b,count=c) for (a,b),c in sorted(confusion.items())],pass_gate=calibration['pass_gate'] and n==32 and scorable==32 and ac==32 and aw==0 and fa==0)
