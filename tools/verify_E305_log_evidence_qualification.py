"""Independent exact forward reference for approximate log arithmetic."""
from pathlib import Path
from fractions import Fraction as F
from math import log,exp,isfinite
import sys,time,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz,sha,prior_checks
from tools.E295_control_spec import SOURCES,ALPHA,CHANNELS,COMPARISONS,SCORE_STEP,SCORE_TOLERANCE
from tools.E295_forward_reference import evidence,source_tables,source_probability
from tools.research_checkpoint_helpers import check_guard

T=time.perf_counter();R=Path('results/E305/v1');reg=load('data/metadata/E305_preregistration.json');audit=load('data/metadata/E305_audit_registration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256'],**audit['code']}.items():assert sha(p)==h,p
assert check_guard('E305_log_evidence_qualification_v1')['worker_returncode']==0
assert load(R/'execution_binding.json')['registration_sha256']==sha('data/metadata/E305_preregistration.json');assert load(R/'fixtures.json')==dict(tests=14,errors=0,failures=0,pass_=True)
LT=reg['absolute_log_tolerance'];MT=reg['absolute_moment_tolerance'];ST=reg['sum_conservation_tolerance'];old=readgz('results/E297/v1/observation_records.jsonl.gz');records=readgz(R/'observation_records.jsonl.gz');assert len(records)==len(old)==692
def reference_log(p):return log(p.numerator)-log(p.denominator)
wordchecks=paths=moments=0;maxlog=maxmoment=0.;refs={}
for i,(r,(si,ci,raw)) in enumerate(zip(records,COMPARISONS)):
 assert (r['index'],r['source_index'],r['channel_index'],r['observation'])==(i,si,ci,raw);ref=evidence(raw,SOURCES[si],ALPHA,CHANNELS[ci]);refs[si,ci,raw]=ref;wordchecks+=ref['word_checks'];paths+=ref['complete_paths'];a=r['analysis'];b=r['evidence_only'];assert a['arithmetic']=='BINARY64_LOG_APPROXIMATE_NOT_EXACT' and a['no_state_or_path_pruning'] and a['complete'] and a['no_word_mode'] and a['supported']==b['supported']==ref['supported']
 assert (a['action_states'],a['growth_states'])==(b['action_states'],b['growth_states'])==(old[i]['analysis']['action_states'],old[i]['analysis']['growth_states']);le=0.;me=0.
 if ref['supported']:
  le=abs(a['log_evidence']-reference_log(ref['evidence']));assert le<=LT and abs(a['log_evidence']-b['log_evidence'])<=LT and abs(sum(a['length_posterior'].values())-1)<=ST and isfinite(a['log_evidence'])
 else:assert a['log_evidence'] is None and a['evidence_display']==0 and not a['evidence_display_underflow'] and a['length_posterior']=={}
 for key in ('chosen_rules','chosen_background'):
  assert len(a[key])==len(ref[key]);moments+=len(a[key])
  me=max(me,*[abs(x-float(v)) for x,v in zip(a[key],ref[key])],0.)
 me=max(me,abs(a['chosen_literals']-float(ref['chosen_literals'])));contexts={ast.literal_eval(k):v for k,v in a['context_counts'].items()};assert contexts.keys()==ref['context_counts'].keys()
 for ctx,v in ref['context_counts'].items():me=max(me,abs(contexts[ctx]-float(v)))
 lengths={int(k):v for k,v in a['length_posterior'].items()};assert lengths.keys()==ref['length_posterior'].keys()
 for n,v in ref['length_posterior'].items():me=max(me,abs(lengths[n]-float(v)))
 assert me<=MT and r['absolute_log_error']==le and r['maximum_moment_error']==me;maxlog=max(maxlog,le);maxmoment=max(maxmoment,me);moments+=len(contexts)+len(lengths)+1
 actions=sum(a['chosen_rules'])+sum(a['chosen_background'])+a['chosen_literals'];assert abs(actions-sum(contexts.values()))<=ST;c=CHANNELS[ci];consumed=a['chosen_literals']+sum(len(s)*v for (s,u),v in zip(c['rules'],a['chosen_rules']))+sum((j%c['bound']+1)*v for j,v in enumerate(a['chosen_background']));assert abs(consumed-sum(n*v for n,v in lengths.items()))<=ST
 if time.perf_counter()-T>900:raise RuntimeError('registered mathematical audit cap')
assert wordchecks==70048
tables=[source_tables(wc,ALPHA)[1] for wc in SOURCES];boundaries=readgz(R/'source_boundary_records.jsonl.gz');original_boundaries=readgz('results/E297/v1/source_boundary_records.jsonl.gz');assert len(boundaries)==len(original_boundaries)==254;maxbound=0.
for r,oldrow in zip(boundaries,original_boundaries):
 assert (r['source_index'],r['word'])==(oldrow['source_index'],oldrow['word']);p=source_probability(r['word'],tables[r['source_index']]);err=abs(r['log_probability']-reference_log(p));assert err==r['absolute_error'] and err<=LT;maxbound=max(maxbound,err)
scores=readgz(R/'score_records.jsonl.gz');oldscore=readgz('results/E297/v1/score_records.jsonl.gz');assert len(scores)==len(oldscore);supported=0;maxscore=0.
for r,original in zip(scores,oldscore):
 keys=('source_index','channel_index','observation','rule_index','supported');assert all(r[k]==original[k] for k in keys)
 if not r['supported']:continue
 si,ci,raw,ri=(r[k] for k in keys[:4]);ref=refs[si,ci,raw];c=CHANNELS[ci];w=c['weights'][ri];analytic=ref['chosen_rules'][ri]
 for (remaining,mask),n in ref['context_counts'].items():
  if ri in mask:analytic-=n*w/(1+len(c['units'])*remaining*c['background']+sum((c['weights'][k] for k in mask),F()))
 assert abs(r['analytic_score']-float(analytic))<=MT
 for slot,sign in enumerate((-1,1)):
  weights=list(c['weights']);weights[ri]=w*F(str(exp(sign*SCORE_STEP)));assert F(*r['perturbed_weights'][slot])==weights[ri];z=evidence(raw,SOURCES[si],ALPHA,dict(c,weights=tuple(weights)))['evidence'];assert abs(r['perturbed_log_evidence'][slot]-reference_log(z))<=LT
 numeric=(r['perturbed_log_evidence'][1]-r['perturbed_log_evidence'][0])/(2*SCORE_STEP);err=abs(numeric-r['analytic_score']);assert numeric==r['numeric_score'] and err==r['error'] and err<SCORE_TOLERANCE;maxscore=max(maxscore,err);supported+=1
extremes=readgz(R/'extreme_support_records.jsonl.gz');assert len(extremes)==2;maxextreme=0.
for r,(p,n) in zip(extremes,((F(1,10),400),(F(1,10**1000),2))):
 assert F(*r['character_probability'])==p and r['length']==n;a=r['analysis'];pi=p**n*(1-p);err=abs(a['log_evidence']-reference_log(pi));assert err==r['absolute_log_error'] and err<=LT and a['supported'] and a['evidence_display']==0 and a['evidence_display_underflow'] and isfinite(a['log_evidence']) and a['chosen_literals']==n and a['length_posterior']=={str(n):1.};maxextreme=max(maxextreme,err)
s=load(R/'summary.json');expected=dict(comparisons=692,source_boundary_words=254,supported_comparisons=sum(r['analysis']['supported'] for r in records),supported_score_checks=supported,unsupported_scores=len(scores)-supported,extreme_underflow_supported_cases=2,maximum_log_error=maxlog,maximum_moment_error=maxmoment,maximum_boundary_error=maxbound,maximum_score_error=maxscore,maximum_extreme_log_error=maxextreme,arithmetic='BINARY64_LOG_APPROXIMATE_NOT_EXACT',log_tolerance=LT,moment_tolerance=MT,sum_tolerance=ST,score_tolerance=SCORE_TOLERANCE,no_corpus_or_word_mode=True,no_state_or_path_pruning=True)
for k,v in expected.items():assert s[k]==v,(k,s[k],v)
pred=dict(all692_approximate_probabilities_moments_and_counters_within_frozen_tolerances=True,all254_source_boundaries_and_conservation=True,all52_supported_scores_and_two_extreme_positive_support_controls=True,all14_fixtures_and_operational_300seconds_1GiB=s['seconds']<=300 and s['memory']['peak_working_set_bytes']<2**30);assert supported==52 and s['predictions']==pred and s['joint_numerical_qualification_pass']==all(pred.values())
numerical=time.perf_counter()-T;prior=prior_checks();dump(R/'validation.json',dict(status='pass',predictions=pred,joint_numerical_qualification_pass=all(pred.values()),complete_observations=692,original_probability_terms=wordchecks,labelled_writing_paths=paths,moment_entries=moments,source_boundary_words=254,scientific_fixtures=14,supported_score_checks=52,underflow_support_cases=2,maximum_log_error=maxlog,maximum_moment_error=maxmoment,maximum_score_error=maxscore,no_log_producer_or_reverse_probability_import=True,no_certified_global_error_bound=True,prior_unique_hash_checks=len(prior),numerical_seconds=numerical,total_seconds=time.perf_counter()-T));print(load(R/'validation.json'))
