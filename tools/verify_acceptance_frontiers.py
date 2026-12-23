"""E058 independent brute enumeration of every saved-score acceptance event."""
import sys,io,unittest
from pathlib import Path
from fractions import Fraction as F
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,prior_checks
reg=load('data/metadata/E058_preregistration.json');prior=prior_checks();assert sha(reg['protocol'])==reg['sha256'] and sha(reg['prior_seal'])==reg['prior_seal_sha256']
for p,h in reg['input_hashes'].items():assert sha(p)==h
start=load('results/E058/v1/started.json');assert start['created_utc']>reg['frozen_utc']
for p,h in start['hashes'].items():assert sha(p)==h
result=load('results/E058/v1/results.json');assert result['oracle_only'] and not result['deployed_thresholds'] and not result['native_text_accessed'];boundaries=decisions=0;seen=[]
for eid,field in [('E056','panels'),('E057','configurations')]:
 for name,panel in load(f'results/{eid}/v1/results.json')[field].items():
  for role in ['calibration','evaluation']:
   rows=[r for r in panel['rows'] if r['role']==role];key=eid+'|'+name+'|'+role;seen.append(key);saved=result['curves'][key];thresholds={F(-1)}
   for r in rows:
    for scenario in ['closed','absent']:
     s=r[scenario]
     if s['scorable'] and s['prediction'] is not None:thresholds.add(F(s['minimum']))
   expected=[]
   for threshold in sorted(thresholds):
    point=dict(threshold=str(threshold),correct=[],wrong=[],absent_false=[])
    for r in rows:
     for scenario in ['closed','absent']:
      s=r[scenario];decisions+=1
      if s['scorable'] and s['prediction'] is not None and F(s['minimum'])<=threshold:
       cat='absent_false' if scenario=='absent' else 'correct' if s['prediction']==r['truth'] else 'wrong';point[cat].append(r['query_id'])
    for cat in ['correct','wrong','absent_false']:point[cat].sort()
    expected.append(point);boundaries+=1
   assert saved['curve']==expected and saved['queries']==len(rows) and saved['experiment']==eid and saved['configuration']==name and saved['role']==role
   assert saved['closed_scorable']==sum(r['closed']['scorable'] for r in rows) and saved['absent_scorable']==sum(r['absent']['scorable'] for r in rows);assert saved['rank_ceiling']==sum(r['closed']['prediction']==r['truth'] for r in rows)
   safe=[r for r in expected if len(r['wrong'])+len(r['absent_false'])==0];best=max(len(r['correct']) for r in safe);assert saved['zero_error_max_correct']==best and saved['zero_error_attaining_boundaries']==[r['threshold'] for r in safe if len(r['correct'])==best]
   target=-(-3*len(rows)//4);assert target==saved['target_correct'];attain=[r for r in expected if len(r['correct'])>=target];assert saved['target_reachable']==bool(attain)
   def describe(point):return dict(threshold=point['threshold'],accepted_correct=len(point['correct']),accepted_wrong=len(point['wrong']),absent_false_accepts=len(point['absent_false']))
   assert saved['target_minimum']==(describe(attain[0]) if attain else None)
   if attain:assert len(attain[0]['absent_false'])==min(len(r['absent_false']) for r in attain)
   known_safe=[r for r in attain if not r['wrong']];assert saved['target_with_zero_known_wrong']==(describe(known_safe[0]) if known_safe else None)
   for a,b in zip(expected,expected[1:]):
    for cat in ['correct','wrong','absent_false']:assert set(a[cat])<=set(b[cat])
assert sorted(seen)==sorted(result['curves']) and len(seen)==32
stream=io.StringIO();suite=unittest.defaultTestLoader.loadTestsFromName('tests.test_acceptance_frontier');test=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite);(ROOT/'results/E058/v1/test_output.txt').write_text(stream.getvalue(),encoding='utf-8');assert test.wasSuccessful();v=dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),prior_unique_hash_checks=len(prior),curves=len(seen),threshold_boundaries=boundaries,scenario_acceptance_checks=decisions,tests=test.testsRun,verifier_sha256=sha('tools/verify_acceptance_frontiers.py'),oracle_only=True,native_text_accessed=False);dump(ROOT/'results/E058/v1/validation.json',v);print(v)
