from pathlib import Path
import sys,time,platform,unittest
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from tools.E269_control_spec import encode
from tools.E282_process_memory import memory
from tools.E339_natural_causal_spec import *
from tools.E339_causal_prediction_helpers import fitted,predict
from src.corpus.causal_source_pairs import adjacent_source_pairs
T=time.perf_counter();reg=load('data/metadata/E339_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert platform.python_version()==reg['python'];R=Path('results/E339/v1');assert not R.exists();R.mkdir(parents=True)
test=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromName('tests.test_E339_causal_source_pairs'));assert test.wasSuccessful() and test.testsRun==10;dump(R/'fixtures.json',dict(tests=10,failures=0,errors=0,pass_=True))
pool={};inventory=[]
for lang in LANGUAGES:
 selected={g:[] for g in GROUPS[lang]};visited=[]
 for paragraph in readgz(Path(f'results/E087/v1/{lang}/paragraph_spans.jsonl.gz')):
  assert paragraph['usage']=='fit'
  if paragraph['group'] not in selected:continue
  rows=adjacent_source_pairs(paragraph,lang);selected[paragraph['group']].extend(rows);visited.append(dict(language=lang,group=paragraph['group'],paragraph_id=paragraph['paragraph_id'],paragraph_text_sha256=paragraph['paragraph_text_sha256'],eligible_whitespace_pairs=len(rows)))
 savegz(R/f'visited_{lang}.jsonl.gz',visited)
 for gi,g in enumerate(GROUPS[lang]):
  rows=selected[g];pool[lang,g]=rows;savegz(R/f'pairs_{lang}_{gi}.jsonl.gz',rows);inventory.append(dict(language=lang,group=g,group_index=gi,all_eligible_pairs=len(rows),fit_available_pairs=min(len(rows),FIT_QUOTA),evaluation_pairs=min(len(rows),EVALUATION_QUOTA),ready=len(rows)>=MIN_GROUP_PAIRS))
ready=all(r['ready'] for r in inventory);dump(R/'source_inventory.json',dict(groups=inventory,readiness_pass=ready,no_group_replacement=True,source_pair_only_not_native=True))
models=rows=0
if ready:
 for lang in LANGUAGES:
  for gi,g in enumerate(GROUPS[lang]):
   training=[r for other in GROUPS[lang] if other!=g for r in pool[lang,other][:FIT_QUOTA]];evaluation=pool[lang,g][:EVALUATION_QUOTA];pairs=tuple((r['previous'],r['target']) for r in training);model,snapshot=fitted(pairs)
   dump(R/f'fit_{lang}_{gi}.json',encode(snapshot));savegz(R/f'fit_references_{lang}_{gi}.jsonl.gz',training);pred,score=predict(model,evaluation);savegz(R/f'predictions_{lang}_{gi}.jsonl.gz',encode(pred));dump(R/f'score_{lang}_{gi}.json',dict(language=lang,group=g,group_index=gi,fit_pairs=len(training),**score));models+=1;rows+=len(pred)
   dump(R/'progress.json',dict(models=models,evaluation_rows=rows,seconds=time.perf_counter()-T));print(dict(models=models,evaluation_rows=rows),flush=True)
   if time.perf_counter()-T>PRODUCER_SECONDS:dump(R/'incomplete.json',dict(stage='natural_contrast',models=models,reason='registered1200secondcap',gates_not_scored=True));sys.exit(2)
else:dump(R/'readiness_failure.json',dict(reason='fixed8group source pair support below25; no replacement or quota rescue',groups=inventory,no_model_fitting_or_scores=True))
elapsed=time.perf_counter()-T;mem=memory();dump(R/'predictions_frozen.json',dict(readiness_pass=ready,all_predictions_frozen_before_aggregate_comparison=True,hashes={p.as_posix():sha(p) for p in sorted(R.glob('predictions_*.jsonl.gz'))}|{p.as_posix():sha(p) for p in sorted(R.glob('score_*.json'))},no_held_group_parameter_fit=True))
dump(R/'producer_summary.json',dict(status='complete_ungraded' if ready else 'readiness_failed_no_scores',source_readiness_pass=ready,models=models,evaluation_pairs=rows,scientific_fixtures=10,seconds=elapsed,memory=mem,operational=elapsed<=PRODUCER_SECONDS and mem['peak_working_set_bytes']<2**30,no_native_counts_or_copying_identification=True,registration_sha256=sha('data/metadata/E339_preregistration.json')))
print(dict(source_readiness=ready,models=models,rows=rows))
