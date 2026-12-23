"""E061 source-score inference and strict calibration with fixed numerical ties."""
import math
EPS=1e-12
def infer_scores(scores):
 numeric={k:float(v) for k,v in scores.items()};finite=[v for v in numeric.values() if math.isfinite(v)]
 if not finite:return dict(scorable=False,distances={k:str(v) for k,v in numeric.items()},nearest=[],prediction=None,minimum=None)
 low=min(finite);winners=sorted(k for k,v in numeric.items() if math.isfinite(v) and abs(v-low)<=EPS)
 return dict(scorable=True,distances={k:str(v) for k,v in sorted(numeric.items())},nearest=winners,prediction=winners[0] if len(winners)==1 else None,minimum=str(low))
def calibrate(rows):
 if len(rows)!=16 or not all(r['closed']['scorable'] and r['absent']['scorable'] for r in rows):return dict(pass_gate=False,reason='support_or_count_failure',threshold=None)
 if not all(r['closed']['prediction']==r['truth'] for r in rows):return dict(pass_gate=False,reason='closed_rank_failure',threshold=None)
 hi=max(float(r['closed']['minimum']) for r in rows);lo=min(float(r['absent']['minimum']) for r in rows)
 if not (math.isfinite(hi) and math.isfinite(lo) and hi+EPS<lo):return dict(pass_gate=False,reason='no_strict_distance_separation',threshold=None,max_known=str(hi),min_absent=str(lo))
 return dict(pass_gate=True,reason='strict_calibration_separation',threshold=str((hi+lo)/2),max_known=str(hi),min_absent=str(lo))
