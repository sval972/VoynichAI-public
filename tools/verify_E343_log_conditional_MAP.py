from pathlib import Path
from fractions import Fraction as F
from decimal import localcontext,Decimal as D
from math import log,isfinite
import sys,time,platform
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.E343_log_MAP_spec import *
from tools.E342_enumeration_reference import map_reference
from tools.E343_decimal_MAP_reference import posterior as decimal_posterior,rowsD,step as decimal_step,objective as decimal_objective
T=time.perf_counter();reg=load('data/metadata/E343_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert platform.python_version()==reg['python'];R=Path('results/E343/v1');assert not (R/'validation.json').exists();s=load(R/'producer_summary.json');assert s['status']=='complete_ungraded'
comparisons=0;max_error=0.0
def close(a,b,absolute=SHORT_ABS,relative=SHORT_REL):
 global comparisons,max_error
 a=float(a);b=float(b);assert isfinite(a) and isfinite(b);error=abs(a-b);assert error<=max(absolute,relative*max(abs(a),abs(b))),(a,b,error,absolute,relative);comparisons+=1;max_error=max(max_error,error)
def nested_close(a,b,absolute=SHORT_ABS,relative=SHORT_REL):
 assert set(a)=={str(k) for k in b}
 for k,v in a.items():
  target=b[int(k)] if k.isdigit() and int(k) in b else b[k]
  if isinstance(v,dict):nested_close(v,target,absolute,relative)
  else:close(v,target,absolute,relative)
def dec(v):
 if isinstance(v,list) and len(v)==2 and all(isinstance(x,int) and not isinstance(x,bool) for x in v):return F(*v)
 if isinstance(v,list):return [dec(x) for x in v]
 if isinstance(v,dict):return {k:dec(x) for k,x in v.items()}
 return v
def lnF(v):return log(v.numerator)-log(v.denominator)
exact_cases={(r['profile'],r['previous'],r['target']):dec(r) for r in readgz('results/E342/v1/posterior_cases.jsonl.gz')};cases=readgz(R/'posterior_cases.jsonl.gz');assert len(cases)==315 and {(r['profile'],r['previous'],r['target']) for r in cases}==set(exact_cases)
for r in cases:
 e=exact_cases[r['profile'],r['previous'],r['target']];close(r['log_probability'],lnF(e['probability']));nested_close(r['counts'],e['counts']);nested_close(r['stop_positions'],e['stop_positions']);close(r['expected_consumed_input'],e['expected_consumed_input'])
exact_updates={(r['profile'],r['dataset'],r['mode']):dec(r) for r in readgz('results/E342/v1/MAP_updates.jsonl.gz')};updates=readgz(R/'one_step_updates.jsonl.gz');assert len(updates)==36 and {(r['profile'],r['dataset'],r['mode']) for r in updates}==set(exact_updates)
for r in updates:
 e=exact_updates[r['profile'],r['dataset'],r['mode']];nested_close(r['new_rows'],e['new_rows']);nested_close(r['details']['expected_counts'],e['details']['expected_counts']);close(r['objective_before'],lnF(e['objective_before'])/10,OBJECTIVE_ABS,OBJECTIVE_REL);close(r['objective_after'],lnF(e['objective_after'])/10,OBJECTIVE_ABS,OBJECTIVE_REL)
 assert len(r['details']['records'])==len(e['details']['records'])
 for a,b in zip(r['details']['records'],e['details']['records']):
  assert a['previous']==b['previous'] and a['target']==b['target'];close(a['edit_log_probability'],lnF(b['edit_probability']));close(a['background_log_probability'],lnF(b['background_probability']));close(a['mixture_log_probability'],lnF(b['mixture_probability']));close(a['edit_responsibility'],b['edit_responsibility'])
histories=readgz(R/'iterative_histories.jsonl.gz');assert len(histories)==12 and {(r['dataset'],r['mode']) for r in histories}=={(d,m) for d in DATASETS for m in MODES};exact_iterative=0;decimal_iterative=0;tolerated_negative=0;decimal_negative=0
with localcontext() as context:
 context.prec=80
 for history in histories:
  pairs=DATASETS[history['dataset']];weight=MODES[history['mode']];dr=rowsD(PROFILES['UNIFORM']);exact_rows=PROFILES['UNIFORM'];before=decimal_objective(dr,pairs,weight);assert history['iterations']==16 and len(history['history'])==16
  for i,h in enumerate(history['history']):
   assert h['iteration']==i+1;new,counts,rhos=decimal_step(dr,pairs,weight);after=decimal_objective(new,pairs,weight);nested_close(h['rows'],new);close(h['objective_before'],before,OBJECTIVE_ABS,OBJECTIVE_REL);close(h['objective_after'],after,OBJECTIVE_ABS,OBJECTIVE_REL)
   assert h['change']==h['objective_after']-h['objective_before'];assert h['tolerance']==1e-10*max(1,abs(h['objective_before']));assert h['change']>=-h['tolerance'];assert h['tolerated_negative_change']==(h['change']<0);tolerated_negative+=h['tolerated_negative_change']
   if after<before:decimal_negative+=1;assert before-after<D('1e-65')
   for row in h['rows'].values():assert abs(sum(row.values())-1)<=1e-12 and all(v>0 and isfinite(v) for v in row.values())
   if i<2:
    e=map_reference(exact_rows,pairs,weight);nested_close(h['rows'],e['rows']);exact_rows=e['rows'];exact_iterative+=1
   dr=new;before=after;decimal_iterative+=1;assert time.perf_counter()-T<=900
  nested_close(history['final_rows'],dr)
 stress=readgz(R/'stress_cases.jsonl.gz');assert len(stress)==3;underlinear=0;stress_errors=[]
 for i,r in enumerate(stress):
  assert r['index']==i and (r['previous'],r['target'])==STRESS[i];d=decimal_posterior(EXTREME,*STRESS[i]);error=abs(r['log_probability']-float(d['log_probability']));stress_errors.append(error);close(r['log_probability'],d['log_probability'],STRESS_ABS,STRESS_REL);nested_close(r['counts'],d['counts'],STRESS_ABS,STRESS_REL);nested_close(r['stop_positions'],d['stop_positions'],STRESS_ABS,STRESS_REL);close(r['expected_consumed_input'],d['expected_consumed_input'],STRESS_ABS,STRESS_REL)
  if d['probability']<D(float.fromhex('0x0.0000000000001p-1022')):underlinear+=1;assert isfinite(r['log_probability'])
  assert time.perf_counter()-T<=900
fixtures=load(R/'fixtures.json');assert fixtures==dict(tests=14,failures=0,errors=0,pass_=True)
math_seconds=time.perf_counter()-T;gates=dict(exact_posteriors_match=len(cases)==315,exact_one_step_match=len(updates)==36,iterative_exact_Decimal_and_guards=exact_iterative==24 and decimal_iterative==192,stress_underflow_resilience=len(stress)==3 and underlinear>=1,scientific_fixtures=fixtures['pass_']);prior=prior_checks()
dump(R/'validation.json',dict(status='pass',qualification_pass=all(gates.values()),gates=gates,exact_posterior_cases=315,exact_one_step_updates=36,exact_iterative_updates=exact_iterative,Decimal_iterative_updates=decimal_iterative,Decimal_precision=80,stress_cases=3,stress_cases_below_smallest_binary64_linear=underlinear,stress_log_absolute_errors=stress_errors,numerical_scalar_comparisons=comparisons,maximum_absolute_error_across_mixed_quantities=max_error,tolerated_negative_binary64_objective_changes=tolerated_negative,Decimal_roundoff_negative_changes=decimal_negative,scientific_fixtures=14,approximate_not_exact=True,no_iteration_convergence_global_optimum_native_or_mechanism_claim=True,Decimal_reference_independent_numeric_route_shared_forward_backward_math=True,math_seconds=math_seconds,total_seconds=time.perf_counter()-T,prior_unique_hash_checks=len(prior)));print(dict(status='independent_numerical_audit_pass',qualification_pass=all(gates.values()),gates=gates))
