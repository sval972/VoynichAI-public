from pathlib import Path
from collections import Counter
import sys,time,platform,unittest
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from tools.E269_control_spec import encode
from tools.E282_process_memory import memory
from tools.E340_native_causal_spec import *
from tools.E339_causal_prediction_helpers import fitted,predict
from src.corpus.native_causal_pairs import adjacent_native_pairs
T=time.perf_counter();reg=load('data/metadata/E340_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert platform.python_version()==reg['python'];R=Path('results/E340/v1');assert not R.exists();R.mkdir(parents=True)
test=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromName('tests.test_E340_native_causal_pairs'));assert test.wasSuccessful() and test.testsRun==FIXTURES;dump(R/'fixtures.json',dict(tests=FIXTURES,failures=0,errors=0,pass_=True))
split=load('data/metadata/folio_split.json');folds=load('data/metadata/E005_development_folds.json')['folds'];elig={r['group']:r for r in load('results/E329/v1/group_eligibility.json')};union=set(load('results/E329/v1/exclusion_union.json')['groups']);review=load('results/LR027/documentary_exposure_review_v2.json');selected=readgz('results/E330/v1/selected_references.jsonl.gz');assert len(selected)==1959
for r in selected:
 row=r['original_reference']['input_row'];g=r['group'];assert g in GROUPS and r['view'] in VIEWS and split[g]['split']=='train' and r['original_development_fold']==folds[g] and elig[g]['eligible_train'] and g not in union and g not in review['manual_group_inventory'];assert r['role']==('FIRST' if row['token_index']==0 else 'OTHER')
failure=None
try:allpairs=adjacent_native_pairs(selected,VIEWS,GROUPS)
except ValueError as exc:allpairs=[];failure=str(exc)
savegz(R/'all_original_pairs.jsonl.gz',allpairs);pool={(view,g):[r for r in allpairs if r['view']==view and r['group']==g] for view in VIEWS for g in GROUPS};support={view:dict(group_pairs={g:len(pool[view,g]) for g in GROUPS},supported_groups=sum(len(pool[view,g])>=MIN_PAIRS for g in GROUPS)) for view in VIEWS};ready=failure is None and all(r['supported_groups']>=MIN_SUPPORTED_GROUPS for r in support.values())
dump(R/'support.json',dict(input_identity_valid=failure is None,input_identity_failure=failure,witnesses=support,pre_fit_support_pass=ready))
dump(R/'exposure_receipt.json',dict(source='results/E330/v1/selected_references.jsonl.gz',source_sha256=sha('results/E330/v1/selected_references.jsonl.gz'),selected_references=len(selected),original_pairs=len(allpairs),native_TRAIN_only=True,before_model_fitting=True,no_protected_or_excluded_token_read=True,pair_boundary_is_transcription_not_verified_physical_order=True,registration_sha256=sha('data/metadata/E340_preregistration.json')))
models=rows=0
if ready:
 for vi,view in enumerate(VIEWS):
  for gi,g in enumerate(GROUPS):
   training=[r for other in GROUPS if other!=g for r in pool[view,other]];evaluation=pool[view,g];assert training and all(r['group']!=g and r['view']==view for r in training)
   model,snapshot=fitted(tuple((r['previous'],r['target']) for r in training));dump(R/f'fit_{vi}_{gi}.json',encode(snapshot));savegz(R/f'fit_references_{vi}_{gi}.jsonl.gz',training)
   if evaluation:pred,score=predict(model,evaluation)
   else:pred=[];score=dict(evaluation_pairs=0,supported_pairs=0,known_supported_pairs=0,novel_supported_pairs=0,fallback_pairs=0,total_bits={k:0.0 for k in MODELS},mean_bits={k:None for k in MODELS},LOCAL_over_ENDING_bits=None,LOCAL_over_POOL_bits=None,loss_status='unavailable_empty_group')
   savegz(R/f'predictions_{vi}_{gi}.jsonl.gz',encode(pred));dump(R/f'score_{vi}_{gi}.json',dict(view=view,group=g,group_index=gi,fit_pairs=len(training),**score));models+=1;rows+=len(pred)
   dump(R/'progress.json',dict(models=models,evaluation_rows=rows,seconds=time.perf_counter()-T));print(dict(models=models,evaluation_rows=rows),flush=True)
   if time.perf_counter()-T>PRODUCER_SECONDS:dump(R/'incomplete.json',dict(models=models,reason='registered900secondcap',gates_not_scored=True));sys.exit(2)
else:dump(R/'readiness_failure.json',dict(reason='original identity invalid or20pairs in3groups each witness unavailable; no rescue',input_identity_failure=failure,no_model_fitting_or_scores=True))
elapsed=time.perf_counter()-T;mem=memory();dump(R/'predictions_frozen.json',dict(pre_fit_support_pass=ready,all_predictions_frozen_before_aggregate_comparison=True,hashes={p.as_posix():sha(p) for p in sorted(R.glob('predictions_*.jsonl.gz'))}|{p.as_posix():sha(p) for p in sorted(R.glob('score_*.json'))},no_held_group_parameter_fit=True))
dump(R/'producer_summary.json',dict(status='complete_ungraded' if ready else 'readiness_failed_no_scores',pre_fit_support_pass=ready,models=models,evaluation_pairs=rows,scientific_fixtures=FIXTURES,seconds=elapsed,memory=mem,operational=elapsed<=PRODUCER_SECONDS and mem['peak_working_set_bytes']<PEAK_MEMORY_BYTES,no_copying_or_meaning_inference=True,registration_sha256=sha('data/metadata/E340_preregistration.json')));print(dict(prefit_support=ready,models=models,rows=rows))
