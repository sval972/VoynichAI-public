from pathlib import Path
from fractions import Fraction as F
from hashlib import sha256
from datetime import datetime,timezone
import sys,time,json,gc,unittest,platform
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from tools.E269_control_spec import encode
from tools.E294_control_spec import decision,summarize,CONDITIONS
from tools.E282_process_memory import memory
from src.statistics.sparse_spelling_rule_channel import SparseRuleDecoder
from src.statistics.resumable_sparse_rule_fit import continue_sparse_fit
from src.statistics.latent_abbreviation_channel import LatentSupportError
T=time.perf_counter();O=Path('results/E294/v1');reg=load('data/metadata/E294_preregistration.json');runtime=dict(python=platform.python_version(),numpy=np.__version__)
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert runtime==reg['runtime'];rootbinding=sha('data/metadata/E294_preregistration.json')
if not O.exists():O.mkdir(parents=True);dump(O/'execution_binding.json',dict(registration_sha256=rootbinding,runtime=runtime))
else:assert load(O/'execution_binding.json')==dict(registration_sha256=rootbinding,runtime=runtime)
events=O/'execution_events';events.mkdir(exist_ok=True);event=events/f'run_{len(list(events.glob("run_*.json")))+1}.json';dump(event,dict(started_utc=datetime.now(timezone.utc).isoformat(),registration_sha256=rootbinding,resumes_existing_checkpoints=(O/'checkpoints').exists(),runtime=runtime))
suite=unittest.TestSuite([unittest.defaultTestLoader.discover('tests',pattern=pattern) for pattern in ['test_sparse_spelling_rule_channel.py','test_resumable_sparse_rule_fit.py','test_E283_density_and_ties.py']]);f=unittest.TextTestRunner(verbosity=1).run(suite);fixture=dict(tests=f.testsRun,errors=len(f.errors),failures=len(f.failures),pass_=f.wasSuccessful());assert f.wasSuccessful() and f.testsRun==49
if (O/'fixtures.json').exists():assert load(O/'fixtures.json')==fixture
else:dump(O/'fixtures.json',fixture)
lexicons=readgz('results/E280/v1/fold_lexicons.jsonl.gz');inventories=readgz('results/E291/v1/rule_inventories.jsonl.gz');inputs={v:readgz(p) for v,p in [('OLD100','results/E280/v1/candidate_rows.jsonl.gz'),('EXPANDED1000','results/E290/v1/candidate_rows.jsonl.gz')]};index=load(O/'fit_index.json') if (O/'fit_index.json').exists() else [];completed={(r['fold'],r['variant'],r['inventory']):r for r in index}
class RegisteredPause(Exception):pass
def check_pause():
    if (O/'pause_requested.json').exists():raise RegisteredPause('human allowance stopping request')
    if time.perf_counter()-T>5400:raise RegisteredPause('registered ninety-minute execution cap')
try:
    for inventory in inventories:
        fold,variant,label=inventory['fold'],inventory['variant'],inventory['inventory'];lex=lexicons[fold];key=(fold,variant,label);binding=sha256(json.dumps(dict(registration_sha256=rootbinding,fold=fold,variant=variant,inventory=label,runtime=runtime),sort_keys=True).encode()).hexdigest();prefix_name=f'fold_{fold}_{variant}_{label}';fitpath=O/'fits'/f'{prefix_name}.jsonl.gz';fitpath.parent.mkdir(exist_ok=True)
        if key in completed:assert sha(completed[key]['path'])==completed[key]['sha256'] and completed[key]['binding_sha256']==binding;continue
        check_pause();prior=[(r['word'],F(2*r['count']+1,lex['lexical_denominator'])) for r in lex['word_counts']];rules=tuple((r['spelling'],r['unit']) for r in inventory['rules']);decoder=SparseRuleDecoder(prior,lex['marker_units'],8,rules,F(1,1000),150000,100000);data=[(r['surface'],r['count']) for r in inputs[variant] if r['fold']==fold];folder=O/'checkpoints'/prefix_name;folder.mkdir(parents=True,exist_ok=True);snapshots=sorted(folder.glob('iteration_*.json'));prefix=[]
        if snapshots:
            previous=load(snapshots[-1]);assert previous['binding_sha256']==binding;prefix=previous['state']['trace'];assert previous['state']['iterations_completed']==len(prefix)-1
        def checkpoint(state):
            requested=(O/'pause_requested.json').exists() or time.perf_counter()-T>5400;it=state['iterations_completed']
            if it%5==0 or it==60 or requested:
                payload=dict(binding_sha256=binding,state=state);path=folder/f'iteration_{it:03d}.json'
                if path.exists():assert load(path)==payload
                else:dump(path,payload)
                dump(O/'progress.json',dict(phase='FIT',fold=fold,variant=variant,inventory=label,completed_fits=len(index),iteration=it,log_likelihood=state['trace'][-1]['log_likelihood'],penalized_objective=state['trace'][-1]['penalized_objective'],seconds=time.perf_counter()-T,memory=memory()));print(dict(fold=fold,variant=variant,inventory=label,iteration=it,seconds=time.perf_counter()-T),flush=True)
            if requested:check_pause()
        fit=continue_sparse_fit(decoder,data,60,prefix,checkpoint);pilot=readgz(f'results/E292/v1/fold_{fold}_{variant}_{label}.jsonl.gz')[0]['statistics'];assert fit['trace'][0]['log_likelihood']==pilot['log_likelihood'] and fit['trace'][0]['penalized_objective']==pilot['penalized_objective'];savegz(fitpath,[encode(dict(fold=fold,variant=variant,inventory=label,rules=rules,units=lex['marker_units'],bound=8,background=F(1,1000),selected_occurrences=sum(n for raw,n in data),unique_observations=len(data),binding_sha256=binding,runtime=runtime,fit=fit))]);descriptor=dict(fold=fold,variant=variant,inventory=label,path=fitpath.as_posix(),sha256=sha(fitpath),binding_sha256=binding);index.append(descriptor);completed[key]=descriptor;dump(O/'fit_index.json',index);del decoder,fit,pilot;gc.collect();check_pause()
    assert len(index)==20;dump(O/'all_fits_frozen_before_evaluation.json',dict(fits=20,paths={r['path']:r['sha256'] for r in index},registration_sha256=rootbinding,no_target_queries_or_answers_read_before_all_fits=True,seconds=time.perf_counter()-T))
except RegisteredPause as e:dump(events/(event.stem+'_paused.json'),dict(phase='FIT',reason=str(e),completed_fits=len(index),gates_not_scored=True,seconds=time.perf_counter()-T));print(dict(status='CHECKPOINTED',reason=str(e)),flush=True);sys.exit(0)
except Exception as e:dump(events/(event.stem+'_failed.json'),dict(phase='FIT',reason=repr(e),completed_fits=len(index),gates_not_scored=True,seconds=time.perf_counter()-T));raise
# New target observation content enters only after every model is frozen.
oldobs=readgz('results/E286/v1/observation_vectors.jsonl.gz');queries=[dict(observation_index=r['observation_index'],fold=r['fold'],surface=r['surface']) for r in oldobs];dump(O/'evaluation_queries.json',queries);baseline={r['observation_index']:r['analyses']['BACKGROUND_ONLY'] for r in oldobs};vectors=readgz(O/'observation_progress.jsonl.gz') if (O/'observation_progress.jsonl.gz').exists() else [];done={r['observation_index'] for r in vectors};fits=[]
try:
    for lex in lexicons:
        fold=lex['fold'];prior=[(r['word'],F(2*r['count']+1,lex['lexical_denominator'])) for r in lex['word_counts']];models={}
        for variant,label in CONDITIONS:
            descriptor=completed[fold,variant,label];saved=readgz(descriptor['path'])[0];rules=tuple(tuple(r) for r in saved['rules']);models[variant,label]=(SparseRuleDecoder(prior,lex['marker_units'],8,rules,F(1,1000),150000,100000),saved['fit']['theta']);fits.append(saved)
        for query in [r for r in queries if r['fold']==fold and r['observation_index'] not in done]:
            check_pause();analyses=dict(BACKGROUND_ONLY=baseline[query['observation_index']])
            for (variant,label),(model,theta) in models.items():
                for kind,params in [('UNIFORM',[0.]*len(theta)),('LATENT',theta)]:
                    try:stats=model.observation_statistics(query['surface'],params)
                    except LatentSupportError:
                        compiled=model.compile(query['surface']);assert compiled['candidates']==0;stats=dict(evidence=0.,posterior={},conditional_probabilities={},context_counts={},chosen_rules=[0.]*len(theta),chosen_background=[0.]*(len(lex['marker_units'])*8),groups=0,inverse_states=compiled['states'])
                    analyses[f'{variant}/{label}/{kind}']=dict(**decision(stats),statistics=stats)
            assert len({tuple(sorted(r['statistics']['posterior'])) for r in analyses.values()})==1;vectors.append(dict(**query,status='COMPLETE',analyses=analyses));done.add(query['observation_index'])
            if len(vectors)%25==0:savegz(O/'observation_progress.jsonl.gz',encode(vectors));dump(O/'progress.json',dict(phase='EVALUATION',queries=len(vectors),seconds=time.perf_counter()-T,memory=memory()));print(dict(evaluation_queries=len(vectors),seconds=time.perf_counter()-T),flush=True)
        del models;gc.collect()
except RegisteredPause as e:savegz(O/'observation_progress.jsonl.gz',encode(vectors));dump(events/(event.stem+'_paused.json'),dict(phase='EVALUATION',reason=str(e),completed_queries=len(vectors),gates_not_scored=True,seconds=time.perf_counter()-T));print(dict(status='CHECKPOINTED',reason=str(e)),flush=True);sys.exit(0)
except Exception as e:savegz(O/'incomplete_observations.jsonl.gz',encode(vectors));dump(events/(event.stem+'_failed.json'),dict(phase='EVALUATION',reason=repr(e),completed_queries=len(vectors),gates_not_scored=True,seconds=time.perf_counter()-T));raise
vectors.sort(key=lambda r:r['observation_index']);assert len(vectors)==427;savegz(O/'observation_progress.jsonl.gz',encode(vectors));savegz(O/'observation_vectors.jsonl.gz',encode(vectors));dump(O/'all_vectors_frozen_before_answers.json',dict(paths={p:sha(p) for p in [str(O/'observation_vectors.jsonl.gz')]},queries=427,no_answers_read_before_all_vectors=True,seconds=time.perf_counter()-T));lookup={r['observation_index']:r for r in vectors};oldcases=readgz('results/E286/v1/case_records.jsonl.gz');cases=[]
for old in oldcases:
    truth=old['original_reference']['dipl'];analyses={}
    for label,a in lookup[old['observation_index']]['analyses'].items():
        stats=a['statistics'];post=stats['posterior'];analyses[label]=dict(**{k:v for k,v in a.items() if k!='statistics'},truth=dict(exact_mode=a['mode']==truth,positive_candidate=truth in post,posterior=post.get(truth,0.)))
    cases.append(dict(**{k:v for k,v in old.items() if k!='analyses'},analyses=analyses))
savegz(O/'case_records.jsonl.gz',cases);summary=summarize(cases,fits,427,load('results/E286/v1/summary.json'));summary.update(fit_conditions=20,training_occurrences=dict(OLD100=500,EXPANDED1000=5000),all_model_fits_frozen_before_queries=True,exact_checkpoint_bindings=True,runtime=runtime,seconds=time.perf_counter()-T,memory=memory());dump(O/'summary.json',summary);dump(events/(event.stem+'_completed.json'),dict(status='complete',fits=20,queries=427,cases=500,seconds=time.perf_counter()-T));print(dict(status='producer complete',predictions=summary['predictions']))
