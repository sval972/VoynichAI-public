from pathlib import Path
from datetime import datetime,timezone
import sys,gzip,json,math,subprocess
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.source2_verification_helpers import graph_probability,greedy
from src.imaging.export_ctc32 import loss_gradient32
from src.imaging.export_prefix_beam32 import prefix_beam_export32
O=Path('results/E171/v1');assert not (O/'validation.json').exists();r=load('data/metadata/E171_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
q=subprocess.run([sys.executable,'-m','unittest',*r['fixture_modules']],capture_output=True,text=True);assert q.returncode==0 and 'Ran 16 tests' in q.stderr
F=np.load(O/'score_matrices.npz');A=load(O/'target_audits.json');D=load(O/'decoder_audits.json');I=load(O/'infeasible_targets.json');distributions=json.loads(gzip.decompress((O/'exact_distributions.json.gz').read_bytes()));targets=[[],[30],[31],[30,31],[31,31],[14],[30,31,30]];n=paths=graphs=derivatives=bounds=0;maxfinite=maxloss=maxgrad=0.;expected_targets=[];expected_rejected=[];disagreements=0
for T in (1,2,3):
 for variant,name in enumerate(('ordinary','punctuation_favored','punctuation_suppressed')):
  key=f'T{T}_{name}';a=np.random.default_rng(171000+100*T+variant).normal(0,.7,(T,32));a[:,30:]+=3 if variant==1 else (-3 if variant==2 else 0);assert np.array_equal(F[key],a);n+=1;paths+=32**T
  dist=next(z for z in distributions if z['matrix']==key);values={tuple(z['labels']):z['probability'] for z in dist['sequences']};assert len(values)==len(dist['sequences']) and abs(sum(values.values())-1)<1e-10
  for target,mass in values.items():assert abs(math.log(mass)-graph_probability(a,target))<1e-10;graphs+=1
  for target in targets:
   required=len(target)+sum(x==y for x,y in zip(target,target[1:]))
   if required>T:
    expected_rejected.append(dict(matrix=key,target=target,minimum_steps=required,T=T,rejected=True))
    try:loss_gradient32(a,target)
    except ValueError:continue
    raise AssertionError('Infeasible target not rejected')
   row=next(z for z in A if z['matrix']==key and z['target']==target);expected_targets.append((key,target));independent=-graph_probability(a,target);assert abs(independent-row['exact_loss'])<1e-10 and abs(math.log(row['exact_probability'])+independent)<1e-10;g=np.array(row['CTC_gradient']);h=np.array(row['exhaustive_gradient']);loss,g2=loss_gradient32(a,target);assert np.array_equal(g,g2) and loss==row['CTC_loss'];ld=abs(loss-row['exact_loss']);gd=float(np.max(np.abs(g-h)));assert ld==row['loss_absolute_difference'] and gd==row['gradient_maximum_absolute_difference'];maxloss=max(maxloss,ld);maxgrad=max(maxgrad,gd)
   for t in range(T):
    for c in range(32):
     plus=a.copy();minus=a.copy();plus[t,c]+=1e-5;minus[t,c]-=1e-5;finite=(-graph_probability(plus,target)+graph_probability(minus,target))/(2e-5);delta=abs(finite-g[t,c]);assert delta<2e-8;assert abs(finite-h[t,c])<2e-8;maxfinite=max(maxfinite,delta);derivatives+=1
  d=next(z for z in D if z['matrix']==key);beam=prefix_beam_export32(a,32);assert beam==d['beam'] and d['greedy']==greedy(a);assert abs(d['greedy_probability']-values[tuple(d['greedy'])])<1e-15 and abs(d['beam_exact_probability']-values[tuple(beam['labels'])])<1e-15
  best=max(values,key=lambda k:(values[k],tuple(-v for v in k)));assert d['exact_MAP_labels']==list(best) and d['exact_MAP_probability']==values[best] and d['beam_equals_exact_MAP']==(tuple(beam['labels'])==best);disagreements+=not d['beam_equals_exact_MAP'];assert d['paths']==32**T and d['collapsed_sequences']==len(values)
  for rec,hyp in zip(d['hypothesis_checks'],beam['hypotheses']):
   assert rec['labels']==hyp['labels'] and rec['stored_log_probability']==hyp['stored_log_probability'];lp=graph_probability(a,hyp['labels']);assert abs(lp-rec['exact_log_probability'])<1e-10 and hyp['stored_log_probability']<=lp+1e-10 and rec['valid_lower_bound'];bounds+=1
assert [(z['matrix'],z['target']) for z in A]==expected_targets and I==expected_rejected and len(A)==48 and len(I)==15 and F.files==[z['matrix'] for z in D]
s=load(O/'summary.json');assert s['full_completed'] and s['matrices']==n==9 and s['enumerated_paths']==paths==101472 and s['feasible_target_cases']==48 and s['infeasible_target_cases']==15 and s['beam_hypothesis_bounds']==bounds and s['beam_MAP_disagreements']==disagreements and s['maximum_loss_difference']==maxloss and s['maximum_gradient_difference']==maxgrad and s['primary_numerical_prediction_pass']==(maxloss<=1e-10 and maxgrad<=1e-10)
assert s['manuscript_inputs']==s['model_updates']==0 and not s['physical_glyph_truth_certified'] and not s['new_algorithm_claim'] and not s['CAL_FINAL_unselected_author_test_native_exposed'];prior=prior_checks();dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fixture_tests=16,score_matrices_verified=n,target_cases_verified=len(A),infeasible_targets_verified=len(I),independent_graph_sequence_probabilities=graphs,finite_difference_derivatives=derivatives,maximum_finite_difference_error=maxfinite,beam_hypothesis_bounds_verified=bounds,prior_unique_hash_checks=len(prior),manuscript_inputs=0));print(load(O/'validation.json'),flush=True)
