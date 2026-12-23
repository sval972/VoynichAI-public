from pathlib import Path
from math import log
from decimal import localcontext
import sys,time
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.E345_natural_MAP_spec import *
from tools.E345_audit_helpers import dec,Comparator
from tools.E345_general_path_enumeration import enumerate_posterior
from tools.E345_general_decimal_reference import posterior
from tools.E345_independent_natural_MAP_reference import MAP_step_reference,project
amend=load('data/metadata/E345_archive_audit_amendment_v2.json')
for p,h in amend['bindings'].items():assert sha(p)==h,p
T=time.perf_counter();reg=load('data/metadata/E345_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
R=Path('results/E345/math_v1');assert not (R/'validation.json').exists();cases=dec(readgz(R/'cases.jsonl.gz'));assert len(cases)==72;C=Comparator();paths=updates=tolerated=0
assert {(r['profile'],r['previous'],r['target']) for r in cases}=={(p,x,y) for p in PROFILES for x in PREVIOUS for y in TARGETS}
with localcontext() as ctx:
 ctx.prec=80
 for r in cases:
  rows=PROFILES[r['profile']];x,y=r['previous'],r['target'];e=enumerate_posterior(rows,x,y);d=posterior(rows,x,y);p=r['posterior'];paths+=e['enumerated_paths'];C.close(p['log_probability'],log(e['probability']));C.close(p['log_probability'],d['log_probability']);C.tree(p['counts'],e['counts']);C.tree(p['counts'],d['counts']);assert set(p['stop_positions'])=={str(i) for i in range(len(x)+1)};positions={int(k):v for k,v in p['stop_positions'].items()};C.tree(positions,e['stop_positions']);C.tree(positions,d['stop_positions']);C.close(p['expected_consumed_input'],e['expected_consumed_input']);C.close(p['expected_consumed_input'],d['expected_consumed_input']);assert p['underflowed_posterior_edge_contributions']==0
  pr,receipt=project({k:{c:float(q) for c,q in v.items()} for k,v in rows.items()});assert r['projected_rows']==pr and r['projection_receipt']==receipt and r['projected_word']==enumerate_posterior(pr,x,y)['probability']
 histories=dec(load(R/'histories.json'));assert len(histories)==18 and {(r['profile'],r['dataset'],r['weight']) for r in histories}=={(p,d,w) for p in PROFILES for d in DATASETS for w in (F(1),FITTED_EDIT_WEIGHT)}
 for r in histories:
  rows={k:{c:float(q) for c,q in v.items()} for k,v in PROFILES[r['profile']].items()};assert r['initial']==rows and len(r['history'])==16;records=DATASETS[r['dataset']]
  for i,h in enumerate(r['history']):
   new,before=MAP_step_reference(rows,records,r['weight'],background);C.tree(h['rows'],new);after=MAP_step_reference(h['rows'],records,r['weight'],background)[1];C.close(h['objective_before'],before,5e-10,5e-11);C.close(h['objective_after'],after,5e-10,5e-11);assert h['iteration']==i+1 and h['change']==h['objective_after']-h['objective_before'] and h['tolerance']==1e-10*max(1,abs(h['objective_before'])) and h['change']>=-h['tolerance'] and h['tolerated_negative_change']==(h['change']<0);tolerated+=h['tolerated_negative_change'];rows=h['rows'];updates+=1
  assert r['final']==rows
assert updates==288 and time.perf_counter()-T<MATH_SECONDS;assert load(R/'fixtures.json')==dict(tests=8,failures=0,errors=0,pass_=True);math_seconds=time.perf_counter()-T;prior=prior_checks();dump(R/'validation.json',dict(status='independent_audit_pass',qualification_pass=True,cases=72,projected_exact_words=72,enumerated_paths=paths,histories=18,MAP_updates=updates,scientific_fixtures=8,numerical_scalar_comparisons=C.n,maximum_numerical_absolute_error_across_quantities=C.maximum,Decimal_precision=80,tolerated_negative_objective_changes=tolerated,no_natural_fitting_yet=True,reference_code_independent_mathematics_shared=True,math_seconds=math_seconds,total_seconds=time.perf_counter()-T,prior_unique_hash_checks=len(prior)));print('26-letter qualification PASS before natural fitting')
