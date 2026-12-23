from pathlib import Path
from fractions import Fraction as F
import sys,time,platform,copy
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.E342_conditional_edit_spec import PROFILES,DATASETS,MODES,DERIVATIVE_CASES,words
from tools.E342_enumeration_reference import enumerate_posterior,map_reference,objective,simplex_derivative,LABELS
T=time.perf_counter();reg=load('data/metadata/E342_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert platform.python_version()==reg['python'];R=Path('results/E342/v1');assert not (R/'validation.json').exists();summary=load(R/'producer_summary.json');assert summary['status']=='complete_ungraded'
def dec(v):
 if isinstance(v,list) and len(v)==2 and all(isinstance(x,int) and not isinstance(x,bool) for x in v):return F(*v)
 if isinstance(v,list):return [dec(x) for x in v]
 if isinstance(v,dict):return {k:dec(x) for k,x in v.items()}
 return v
# Paired word lists are strings, so this exact rational decoding is unambiguous here.
def check_case(record,reference):
 assert record['probability']==reference['probability']
 assert record['counts']==reference['counts']
 assert record['stop_positions']=={str(k):v for k,v in reference['stop_positions'].items()}
 assert record['expected_consumed_input']==reference['expected_consumed_input']
def conserved(c,x,y,consumed):
 assert c['INTERIOR']['STOP']+c['END']['STOP']==1
 assert c['INTERIOR']['COPY']+c['INTERIOR']['SUBSTITUTE']+c['INTERIOR']['INSERT']+c['END']['INSERT']==len(y)
 assert c['INTERIOR']['COPY']+c['INTERIOR']['SUBSTITUTE']+c['INTERIOR']['DELETE']==consumed<=len(x)
 assert sum(c['INSERT'].values(),F())==c['INTERIOR']['INSERT']+c['END']['INSERT']
 assert sum(c['SUBSTITUTE'].values(),F())==c['INTERIOR']['SUBSTITUTE']
 assert all(v>=0 for row in c.values() for v in row.values())
cases=[dec(r) for r in readgz(R/'posterior_cases.jsonl.gz')];expected={(p,x,y) for p in PROFILES for x in words(2) for y in words(3)};assert {(r['profile'],r['previous'],r['target']) for r in cases}==expected and len(cases)==315
path_count=0;references={}
for r in cases:
 key=(r['profile'],r['previous'],r['target']);ref=enumerate_posterior(PROFILES[key[0]],key[1],key[2]);check_case(r,ref);conserved(r['counts'],key[1],key[2],r['expected_consumed_input']);assert sum(r['stop_positions'].values(),F())==1;path_count+=ref['enumerated_paths'];references[key]=ref
 assert time.perf_counter()-T<=600
mass_checks=0
for name,rows in PROFILES.items():
 for row,labels in LABELS.items():assert set(rows[row])==set(labels) and sum(rows[row].values(),F())==1 and all(v>0 for v in rows[row].values())
 stop=min(rows['INTERIOR']['STOP'],rows['END']['STOP'])
 for x in words(2):
  total=sum((references[name,x,y]['probability'] for y in words(3)),F());assert 1-(1-stop)**4<=total<1;mass_checks+=1
updates=[dec(r) for r in readgz(R/'MAP_updates.jsonl.gz')];assert len(updates)==36 and {(r['profile'],r['dataset'],r['mode']) for r in updates}=={(p,d,m) for p in PROFILES for d in DATASETS for m in MODES};strict={m:0 for m in MODES};minimum={}
for r in updates:
 rows=PROFILES[r['profile']];pairs=DATASETS[r['dataset']];w=MODES[r['mode']];ref=map_reference(rows,pairs,w);assert r['old_rows']==rows and r['pairs']==[list(v) for v in pairs] and r['weight']==w
 assert r['new_rows']==ref['rows'] and r['details']['expected_counts']==ref['counts'] and r['details']['records']==ref['details'];assert r['details']['iterations']==1 and r['details']['objective']=='conditional_MAP_Dirichlet_shape_1_plus_pseudocount'
 before=objective(rows,pairs,w);after=objective(ref['rows'],pairs,w);assert r['objective_before']==before and r['objective_after']==after and r['objective_ratio']==after/before
 if after>before:strict[r['mode']]+=1
 ratio=after/before
 if r['mode'] not in minimum or ratio<minimum[r['mode']]:minimum[r['mode']]=ratio
 for row,values in ref['rows'].items():assert sum(values.values(),F())==1 and all(v>0 for v in values.values())
 assert time.perf_counter()-T<=600
derivatives=[dec(r) for r in readgz(R/'directional_derivatives.jsonl.gz')];assert len(derivatives)==36 and {(r['profile'],r['previous'],r['target'],r['row']) for r in derivatives}==set(DERIVATIVE_CASES);polynomial_evaluations=0
for r in derivatives:
 derivative,a,b,n=simplex_derivative(PROFILES[r['profile']],r['previous'],r['target'],r['row']);ref=references[r['profile'],r['previous'],r['target']];score=ref['counts'][r['row']][a]/PROFILES[r['profile']][r['row']][a]-ref['counts'][r['row']][b]/PROFILES[r['profile']][r['row']][b]
 assert r['plus']==a and r['minus']==b and r['probability_derivative']==derivative==ref['probability']*score and r['posterior_score']==score;polynomial_evaluations+=n
fixtures=load(R/'fixtures.json');assert fixtures==dict(tests=12,errors=0,failures=0,pass_=True)
# Independent tamper fixtures exercise the oracle boundary, not a second producer.
tamper=0;original=next(r for r in cases if (r['profile'],r['previous'],r['target'])==('UNIFORM','ab','a'));ref=references['UNIFORM','ab','a']
for field in ('probability','counts','stop_positions','expected_consumed_input'):
 changed=copy.deepcopy(original)
 if field=='counts':changed[field]['INTERIOR']['COPY']+=F(1,100)
 elif field=='stop_positions':changed[field]['0']+=F(1,100)
 else:changed[field]+=F(1,100)
 try:check_case(changed,ref)
 except AssertionError:tamper+=1
 else:raise AssertionError('tamper escaped independent oracle')
zero=map_reference(PROFILES['ASYMMETRIC'],DATASETS['MIXED'],F(0));assert zero['rows']==PROFILES['UNIFORM'] and all(d['edit_responsibility']==0 for d in zero['details']);one=map_reference(PROFILES['ASYMMETRIC'],DATASETS['MIXED'],F(1));assert all(d['edit_responsibility']==1 for d in one['details']);assert all(ref['stop_positions'][i]>0 for i in range(3)) and ref['expected_consumed_input']<2
math_seconds=time.perf_counter()-T;gates=dict(posterior_exact_match=len(cases)==315,conservation_simplex_mass=mass_checks==21,directional_derivatives_exact=len(derivatives)==36,one_step_MAP_objective_nondecrease=all(v>=1 for v in minimum.values()) and all(v>0 for v in strict.values()),mixture_responsibilities_and_fixtures=len(updates)==36 and tamper==4 and fixtures['pass_'])
prior=prior_checks();encode=lambda v: [v.numerator,v.denominator] if isinstance(v,F) else {k:encode(x) for k,x in v.items()} if isinstance(v,dict) else v
dump(R/'validation.json',encode(dict(status='pass',qualification_pass=all(gates.values()),gates=gates,posterior_cases=315,MAP_updates=36,derivative_cases=36,polynomial_evaluations=polynomial_evaluations,enumerated_complete_paths=path_count,finite_mass_checks=mass_checks,scientific_fixtures=12,independent_tamper_checks=tamper,strict_objective_increases_by_mode=strict,minimum_objective_ratio_by_mode=minimum,independent_algorithm_no_producer_import=True,no_ML_global_optimum_native_or_mechanism_claim=True,math_seconds=math_seconds,total_seconds=time.perf_counter()-T,prior_unique_hash_checks=len(prior))));print(dict(status='independent_audit_pass',qualification_pass=all(gates.values()),gates=gates))
