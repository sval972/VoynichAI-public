"""Independent E118 draw/count/rational-loss/aggregate replay."""
from pathlib import Path
from datetime import datetime,timezone
import sys,random,math,statistics,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.verify_matched_prediction import inspect_fit
OUT=Path('results/E118/v1');VIEWS=['INCLUSIVE','UNMARKED_PARAGRAPHS']
def main():
 reg=load('data/metadata/E118_preregistration.json');assert sha(reg['protocol'])==reg['sha256'];start=load(OUT/'started.json');assert reg['frozen_utc']<start['created_utc']
 for p,h in {**reg['inputs'],**start['code_hashes']}.items():assert sha(p)==h
 fits=predictions=0;original=0
 for view in VIEWS:
  dest=OUT/view
  for p,h in load(dest/'completed.json')['hashes'].items():assert sha(p)==h
  fit=readgz(f'results/E115/v1/{view}_pool.jsonl.gz');pool=readgz(f'results/E116/v1/{view}/calibration_pool.jsonl.gz');old={n:readgz(f'results/E116/v1/{view}/{n}.jsonl.gz') for n in ['draws','models','predictions','scores']};ds=readgz(dest/'draws.jsonl.gz');ms=readgz(dest/'models.jsonl.gz');ps=readgz(dest/'predictions.jsonl.gz');ss=readgz(dest/'scores.jsonl.gz');assert len(ds)==16 and len(ms)==len(ps)==len(ss)==80
  for rep,(d,o) in enumerate(zip(ds,old['draws'])):
   rng=random.Random(o['seeds']['fit']);first=rng.sample(range(len(fit)),512);excluded=set(first);extension=rng.sample([i for i in range(len(fit)) if i not in excluded],7680);order=first+extension;ii={str(b):sorted(order[:b]) for b in reg['budgets']};assert len(set(order))==8192;assert d==dict(repetition=rep,fit=ii,evaluation=o['evaluation'],fit_seed=o['seeds']['fit']);assert ii['128']==o['fit128'] and ii['512']==o['fit512'];assert all(set(ii[str(a)])<=set(ii[str(b)]) for a,b in zip(reg['budgets'][:-1],reg['budgets'][1:]));ev=[[list(w) for w in pool[i]['content']] for i in d['evaluation']]
   for j,budget in enumerate(reg['budgets']):
    idx=5*rep+j;m,p,s=ms[idx],ps[idx],ss[idx]
    for r in [m,p,s]:assert r['repetition']==rep and r['budget']==budget
    tr=[[list(w) for w in fit[i]['content']] for i in ii[str(budget)]];predictions+=inspect_fit(tr,ev,m,p,s);fits+=1
    if budget in [128,512]:
     for n,new in [('models',m),('predictions',p),('scores',s)]:assert [r for r in old[n] if r['repetition']==rep and r['budget']==budget]==[new]
     original+=1
  saved=load(dest/'summary.json');assert saved==load(OUT/'summary.json')[view]
  for b in reg['budgets']:
   rr=[r for r in ss if r['budget']==b];z=saved['curve'][str(b)];loss={m:statistics.mean(r['score']['bits_per_boundary'][m] for r in rr) for m in ['U','CTX','EDGE']};g=[r['score']['gain']['CTX_minus_EDGE'] for r in rr];n=sum(r['score']['boundaries'] for r in rr);known=sum(r['score']['known_boundaries'] for r in rr)
   for m,value in loss.items():assert abs(z['losses'][m]-value)<1e-12
   assert abs(z['gain']-statistics.mean(g))<1e-12 and z['gain_min']==min(g) and z['gain_max']==max(g) and z['positive_draws']==sum(x>0 for x in g);assert abs(z['known_only_gain']-sum(r['score']['known_bits']['CTX']-r['score']['known_bits']['EDGE'] for r in rr)/known)<1e-12;assert z['boundary_occurrences']==n and z['unknown_occurrences']==n-known and z['unknown_rate']==(n-known)/n;assert z['unseen']=={k:sum(r['score'][k] for r in rr) for k in ['unseen_control','unseen_edge_context','unseen_ending']};assert z['alphabet_sizes']==sorted({r['alphabet_with_unknown'] for r in rr})
   for m in ['U','CTX_extra','EDGE_extra']:assert z['mean_nominal_parameters'][m]==statistics.mean(r['nominal_parameters'][m] for r in rr)
  for m in ['CTX','EDGE']:assert saved['prediction_passes'][m]==(saved['curve']['8192']['losses'][m]<saved['curve']['512']['losses'][m])
  for m in ['U','CTX','EDGE']:assert saved['loss_changes_8192_minus_512'][m]==saved['curve']['8192']['losses'][m]-saved['curve']['512']['losses'][m]
  print(view,'80 models independently verified',flush=True)
 tests=int(re.search(r'Ran (\d+) tests',(OUT/'tests.txt').read_text()).group(1));assert tests==17 and 'OK' in (OUT/'tests.txt').read_text();prior=prior_checks();dump(OUT/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),independent_scorer_sha256=sha('tools/verify_matched_prediction.py'),fits=fits,predictions=predictions,probabilities=3*predictions,original_E116_exact_model_rows=original,tests=tests,prior_unique_hash_checks=len(prior),main_holdout_used=False,new_book_exposure=False));print(load(OUT/'validation.json'))
if __name__=='__main__':main()
