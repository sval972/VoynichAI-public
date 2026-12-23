"""Finite known/unsupported score separation, without selective threshold tuning."""
import math

def nearest(row):
 ds=row['distances']
 if not ds or any(not math.isfinite(x) or x<0 for x in ds):raise ValueError('finite nonnegative distances required')
 low=min(ds);ties=[i for i,v in enumerate(ds) if v==low]
 return low,ties

def separation_audit(known,unsupported):
 if not known:raise ValueError('known controls required')
 correct=[z for z in known if z['base_choice']==z['truth'] and not z['gate_rejected']]
 tau=max((nearest(z)[0] for z in correct),default=None)
 def accepted(z):
  low,ties=nearest(z)
  return bool(tau is not None and not z['gate_rejected'] and len(ties)==1 and low<=tau)
 decisions=[dict(id=z['id'],nearest_distance=nearest(z)[0],accepted=accepted(z),base_choice=z['base_choice'],truth=z['truth']) for z in known+unsupported]
 retained=sum(d['accepted'] and d['base_choice']==d['truth'] for d in decisions[:len(known)])
 bad=sum(d['accepted'] for d in decisions[len(known):]);passed=[nearest(z)[0] for z in unsupported if not z['gate_rejected']];minimum=min(passed) if passed else None
 possible=bool(len(correct)==len(known) and (minimum is None or tau<minimum))
 return dict(tau=tau,known=len(known),known_correct_before_gate=len(correct),known_retained_correct=retained,unsupported=len(unsupported),unsupported_gate_passed=len(passed),unsupported_accepted=bad,min_unsupported_gate_passed=minimum,strict_score_separation_possible=possible,primary_readiness_prediction_pass=retained==len(known) and bad==0,decisions=decisions)