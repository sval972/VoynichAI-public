from pathlib import Path
from datetime import datetime,timezone
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.end_rewrite_forecast import fit,predict,summarize,MODELS
start=time.perf_counter();reg=load('data/metadata/E725_preregistration.json')
for n in ('preregistration','code_freeze','features_freeze'):verify_bindings(load('data/metadata/E725_'+n+'.json')['bindings'])
out=Path('results/E725/v1');assert not (out/'predictions.jsonl.gz').exists();table=load(out/'feature_target_table.json');groups=sorted({r['group_id'] for r in table});forecasts=[];folds=[]
for group in groups:
    training=[r for r in table if r['group_id']!=group];testing=[r for r in table if r['group_id']==group];fitted=fit(training,group,reg['maximum_emission_codepoints'])
    path=out/('fit_'+group+'.json');assert not path.exists();dump(path,fitted);folds.append(dict(held_group=group,fit_path=path.as_posix(),training_targets=len(training),forecast_targets=len(testing)))
    for r in testing:
        for model in MODELS:
            prediction=predict(r['input'],r['prefix_context'],r['suffix_context'],fitted,model,reg['minimum_context_occurrences'])
            forecasts.append(dict(pair_id=r['pair_id'],held_group=group,model=model,input=r['input'],target=r['target'],input_seen_in_training=r['input'] in fitted['training_input_strings'],changed_target=r['changed'],prediction=prediction,correct=prediction['output']==r['target'],rewritten=prediction['output']!=r['input']))
    print('forecast group',group,'targets',len(testing),flush=True)
savegz(out/'predictions.jsonl.gz',forecasts);dump(out/'folds.json',folds);summary=summarize(forecasts);dump(out/'summary.json',summary)
assert time.perf_counter()-start<reg['phase_seconds'] and sum(p.stat().st_size for p in out.rglob('*') if p.is_file())<reg['output_byte_cap']
dump(out/'run_receipt.json',dict(all_complete=True,utc=datetime.now(timezone.utc).isoformat(),groups=len(groups),forecasts=len(forecasts),targets=len(table),models=list(MODELS),seconds=time.perf_counter()-start,no_native_or_protected_or_prior_fit=True))
print(dict(overall=summary['overall'],P1=summary['P1_context_beats_identity'],P2=summary['P2_unseen_changed_correct'],gate=summary['forecast_gate']))
