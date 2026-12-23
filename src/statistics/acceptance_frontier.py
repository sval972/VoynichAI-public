"""E058 exact event sweep; oracle diagnostic only, never a calibrated threshold."""
from fractions import Fraction
from collections import defaultdict
CATEGORIES=['correct','wrong','absent_false']
def frontier(rows):
 events=defaultdict(list)
 for row in rows:
  for scenario in ['closed','absent']:
   r=row[scenario]
   if not r['scorable'] or r['prediction'] is None:continue
   score=Fraction(r['minimum']);assert 0<=score<=1
   category='absent_false' if scenario=='absent' else 'correct' if r['prediction']==row['truth'] else 'wrong'
   events[score].append((category,row['query_id']))
 sets={k:set() for k in CATEGORIES};curve=[dict(threshold='-1',**{k:[] for k in CATEGORIES})]
 for boundary,items in sorted(events.items()):
  for category,qid in items:
   assert qid not in sets[category];sets[category].add(qid)
  curve.append(dict(threshold=str(boundary),**{k:sorted(sets[k]) for k in CATEGORIES}))
 n=len(rows);target=(3*n+3)//4;zero=[p for p in curve if not p['wrong'] and not p['absent_false']];best=max(len(p['correct']) for p in zero);attain=[p for p in curve if len(p['correct'])>=target];safe=[p for p in attain if not p['wrong']]
 def describe(p):return dict(threshold=p['threshold'],accepted_correct=len(p['correct']),accepted_wrong=len(p['wrong']),absent_false_accepts=len(p['absent_false']))
 return dict(queries=n,closed_scorable=sum(r['closed']['scorable'] for r in rows),absent_scorable=sum(r['absent']['scorable'] for r in rows),rank_ceiling=len(sets['correct']),zero_error_max_correct=best,zero_error_attaining_boundaries=[p['threshold'] for p in zero if len(p['correct'])==best],target_correct=target,target_reachable=bool(attain),target_minimum=describe(attain[0]) if attain else None,target_with_zero_known_wrong=describe(safe[0]) if safe else None,curve=curve,oracle_only=True)
