from pathlib import Path
from fractions import Fraction as F
import sys,time
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.E327_control_spec import OBS,SIZES,N,THRESHOLD
from tools.E333_independent_sequence_reference import likelihoods,general_sequence,receipt,compare_receipt
from tools.research_checkpoint_helpers import check_guard
T=time.perf_counter();R=Path('results/E333/v1');reg=load('data/metadata/E333_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
check_guard('E333_exposed_structured_refusal_v1');assert load(R/'fixtures.json')==dict(tests=36,failures=0,errors=0,pass_=True)
null=tuple(tuple(F(*p) for p in r['conditional']) for r in readgz('results/E324/v1/candidate_profiles.jsonl.gz'));alt=tuple(tuple(F(*p) for p in r['conditional']) for r in readgz('results/E331/v1/alternative_profiles.jsonl.gz'));assert len(null)==48 and len(alt)==432
answers={r['world']:r for r in load('results/E327/v1/answers.json')};kinds=('in_family','source_outside','channel_outside');names=('GENERAL','STRUCTURED','HYBRID');grades={str(n):{kind:{name:dict(worlds=0,current_refused=0,any_checkpoint_refused=0,class_confident=0,class_confident_unrefused=0) for name in names} for kind in kinds} for n in SIZES};checks=0;misses=[]
for wi,world in enumerate(load('results/E327/v1/blind_outputs.json')):
 indices=tuple(OBS.index(y) for y in world['outputs']);assert len(indices)==N;old=readgz(f'results/E327/v1/decisions_{wi:03d}.jsonl.gz');saved=readgz(R/f'decisions_{wi:03d}.jsonl.gz');assert len(saved)==len(old)==5;ever={name:False for name in names};kind=answers[world['world']]['kind'];assert kind in kinds
 for n,p,r in zip(SIZES,old,saved):
  assert (r['world'],r['n'],r['class_confident_diagnostic'])==(world['world'],n,p['class_confident_diagnostic']);obs=indices[:n];best=max(likelihoods(null,obs));general=general_sequence(obs,len(OBS));structured=sum(likelihoods(alt,obs),F())/432;qs=dict(GENERAL=general,STRUCTURED=structured,HYBRID=(general+structured)/2)
  assert best==F(*p['refusal']['best_family_likelihood']) and general==F(*p['refusal']['alternative_probability'])
  for name,q in qs.items():
   a=r['numerators'][name];supported=best>0;e=q/best if supported else None;refused=not supported or e>=THRESHOLD;ever[name]=ever[name] or refused;assert (a['supported'],a['refuse'],a['any_checkpoint_refused'])==(supported,refused,ever[name]);compare_receipt(a['numerator'],receipt(q));compare_receipt(a['best_null'],receipt(best));compare_receipt(a['e_value'],receipt(e) if e is not None else None)
   g=grades[str(n)][kind][name];g['worlds']+=1;g['current_refused']+=refused;g['any_checkpoint_refused']+=ever[name];g['class_confident']+=r['class_confident_diagnostic'];g['class_confident_unrefused']+=r['class_confident_diagnostic'] and not ever[name]
   if n==512 and kind!='in_family' and not ever[name]:misses.append(dict(world=world['world'],kind=kind,numerator=name,class_confident=r['class_confident_diagnostic'],display_log2_e=a['e_value']['display_log2_probability']))
  assert r['numerators']['GENERAL']['refuse']==p['refusal']['refuse'] and ever['GENERAL']==p['any_checkpoint_refused'];checks+=1
 dump(R/'audit_progress.json',dict(worlds_checked=wi+1,checkpoints=checks,seconds=time.perf_counter()-T));assert time.perf_counter()-T<=3600
assert checks==960;s=load(R/'producer_summary.json');assert s['checkpoints']==960 and s['numerator_records']==2880 and s['adaptive_exposed_not_fresh'] and s['original_general_records_unchanged'];last=grades['512'];pred=dict(all36_fixtures_960_checkpoints_2880_records_exact=True,structured_and_hybrid_infamily_refusals_atmost4=all(last['in_family'][name]['any_checkpoint_refused']<=4 for name in ('STRUCTURED','HYBRID')),hybrid_changed_channel_atleast24of48=last['channel_outside']['HYBRID']['any_checkpoint_refused']>=24,hybrid_missing_source_atleast44of48=last['source_outside']['HYBRID']['any_checkpoint_refused']>=44,operational_producer900_independent3600_peak1GiB=s['operational'] and time.perf_counter()-T<=3600)
dump(R/'grade_summary.json',grades);dump(R/'unrefused_outside_index.json',misses);numerical=time.perf_counter()-T;prior=prior_checks();dump(R/'validation.json',dict(status='pass',predictions=pred,joint_diagnostic_pass=all(pred.values()),checkpoints=960,numerator_records=2880,scientific_fixtures=36,independent_direct_Fraction_products_no_grouped_or_refusal_probability_import=True,adaptive_exposed_not_fresh_confirmation=True,original_E327_general_and_confidence_retained=True,numerical_seconds=numerical,prior_unique_hash_checks=len(prior),total_seconds=time.perf_counter()-T));print(dict(status='pass',predictions=pred,last=last))
