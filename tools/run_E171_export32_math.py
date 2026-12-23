"""Source-free exhaustive 32-class CTC audit; no manuscript inputs."""
from pathlib import Path
from datetime import datetime,timezone
import sys,itertools,math,gzip,json,time
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from src.imaging.export_ctc32 import loss_gradient32
from src.imaging.export_prefix_beam32 import prefix_beam_export32
from src.imaging.ctc_numpy import greedy_decode
O=Path('results/E171/v1');assert not (O/'summary.json').exists();r=load('data/metadata/E171_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
started=time.perf_counter();matrices={};audits=[];decoders=[];rejected=[];pathcounts=0;distribution=[];maxloss=maxgradient=0.;bounds=0
TARGETS=((),(30,),(31,),(30,31),(31,31),(14,),(30,31,30))
def collapse(path):
 out=[];previous=None
 for n in path:
  if n!=previous and n!=0:out.append(int(n))
  previous=n
 return tuple(out)
for T in (1,2,3):
 for variant,name in enumerate(('ordinary','punctuation_favored','punctuation_suppressed')):
  key=f'T{T}_{name}';a=np.random.default_rng(171000+100*T+variant).normal(0,.7,(T,32))
  if variant==1:a[:,30:]+=3
  if variant==2:a[:,30:]-=3
  matrices[key]=a;paths=np.array(list(itertools.product(range(32),repeat=T)),dtype=np.int16);pathcounts+=len(paths);p=np.exp(a-a.max(axis=1,keepdims=True));p/=p.sum(axis=1,keepdims=True);weights=np.prod(p[np.arange(T)[None,:],paths],axis=1);labels=[collapse(path) for path in paths];d={}
  for target,w in zip(labels,weights):d[target]=d.get(target,0.)+float(w)
  assert abs(sum(d.values())-1)<1e-10;distribution.append(dict(matrix=key,sequences=[dict(labels=list(k),probability=v) for k,v in sorted(d.items())]));exact_best=max(d,key=lambda k:(d[k],tuple(-v for v in k)))
  for target in TARGETS:
   required=len(target)+sum(x==y for x,y in zip(target,target[1:]))
   if required>T:
    try:loss_gradient32(a,target)
    except ValueError:rejected.append(dict(matrix=key,target=list(target),minimum_steps=required,T=T,rejected=True));continue
    raise AssertionError('Infeasible target accepted')
   selected=np.array([k==target for k in labels]);mass=float(weights[selected].sum());posterior=np.zeros_like(p)
   for t in range(T):posterior[t]=np.bincount(paths[selected,t],weights=weights[selected]/mass,minlength=32)
   expected_loss=-math.log(mass);expected_gradient=p-posterior;loss,g=loss_gradient32(a,target);ld=abs(loss-expected_loss);gd=float(np.max(np.abs(g-expected_gradient)));maxloss=max(maxloss,ld);maxgradient=max(maxgradient,gd)
   audits.append(dict(matrix=key,target=list(target),exact_probability=mass,exact_loss=expected_loss,CTC_loss=loss,loss_absolute_difference=ld,gradient_maximum_absolute_difference=gd,CTC_gradient=g.tolist(),exhaustive_gradient=expected_gradient.tolist()))
  beam=prefix_beam_export32(a,32);greedy=greedy_decode(a);checks=[]
  for h in beam['hypotheses']:
   exact=math.log(d[tuple(h['labels'])]);valid=h['stored_log_probability']<=exact+1e-10;assert valid;checks.append(dict(labels=h['labels'],stored_log_probability=h['stored_log_probability'],exact_log_probability=exact,valid_lower_bound=valid));bounds+=1
  decoders.append(dict(matrix=key,T=T,paths=len(paths),collapsed_sequences=len(d),greedy=greedy,beam=beam,exact_MAP_labels=list(exact_best),exact_MAP_probability=d[exact_best],beam_equals_exact_MAP=tuple(beam['labels'])==exact_best,greedy_probability=d[tuple(greedy)],beam_exact_probability=d[tuple(beam['labels'])],hypothesis_checks=checks))
np.savez(O/'score_matrices.npz',**matrices);dump(O/'target_audits.json',audits);dump(O/'decoder_audits.json',decoders);dump(O/'infeasible_targets.json',rejected);(O/'exact_distributions.json.gz').write_bytes(gzip.compress(json.dumps(distribution,separators=(',',':')).encode('utf-8'),mtime=0))
s=dict(created_utc=datetime.now(timezone.utc).isoformat(),full_completed=True,matrices=9,enumerated_paths=pathcounts,feasible_target_cases=len(audits),infeasible_target_cases=len(rejected),beam_hypothesis_bounds=bounds,beam_MAP_disagreements=sum(not z['beam_equals_exact_MAP'] for z in decoders),maximum_loss_difference=maxloss,maximum_gradient_difference=maxgradient,primary_numerical_prediction_pass=maxloss<=1e-10 and maxgradient<=1e-10 and len(rejected)==15,manuscript_inputs=0,model_updates=0,physical_glyph_truth_certified=False,new_algorithm_claim=False,CAL_FINAL_unselected_author_test_native_exposed=False)
dump(O/'summary.json',s);dump(O/'execution.json',dict(seconds=time.perf_counter()-started,artifact_bytes=sum(p.stat().st_size for p in O.rglob('*') if p.is_file()),CPU_only=True));print(s,flush=True)
