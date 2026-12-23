"""Frozen-model free-line ensemble and actual cross-line collision comparison."""
import sys,time,json,gzip,hashlib,unittest,random
from pathlib import Path
from collections import defaultdict
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1124_inputs import records,partition,load,gz,sha
from tools.E1126_model_inputs import parameters,seed
from src.statistics.continuous_line import render
from src.statistics.free_line_sampling import ContinuousGenerator,ResetGenerator,accepted,LineCensor
from src.statistics.cross_line_collision import cohort,comparison,both_views
MODELS=('RESET','CONTINUOUS');VIEWS=('ZL_EVA','IT_EVA')
def write(p,x):
    with (R/p).open('x',encoding='utf-8') as f:json.dump(x,f,indent=2);f.write('\n')
def gzwrite(p,x):
    with (R/p).open('xb') as f:f.write(gzip.compress(json.dumps(x,separators=(',',':')).encode(),mtime=0))
def main():
    start=time.monotonic();reg=load('data/metadata/E1126_preregistration.json');manifest=load('results/E1122/manifest.json')
    for packet in (reg,manifest,load('results/E1124/manifest.json'),load('results/E1125/manifest.json')):
        for p,h in packet['bindings'].items():assert sha(p)==h,p
    tests=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_free_line_sampling.py'));assert tests.wasSuccessful()
    paths=['src/statistics/free_line_sampling.py','src/statistics/cross_line_collision.py','tools/E1126_sampling_oracle.py','tools/E1126_collision_oracle.py',
        'tools/E1126_model_inputs.py','tools/run_E1126.py','tools/audit_E1126.py','tests/test_free_line_sampling.py']
    write('data/metadata/E1126_code_freeze.json',dict(utc=datetime.now(timezone.utc).isoformat(),before_native_draws=True,tests=tests.testsRun,bindings={p:sha(p) for p in paths}))
    out=R/'results/E1126/v1';out.mkdir(parents=True,exist_ok=False);completed=0;attempts_count=0;active=None
    write('results/E1126/v1/started.json',dict(utc=datetime.now(timezone.utc).isoformat(),derived_TRAIN_only=True,new_fit=False,cohorts=39,executable=sys.executable))
    def budget():
        assert time.monotonic()-start<reg['phase_seconds'],'900-second production phase cap'
        assert sum(p.stat().st_size for p in out.rglob('*') if p.is_file())<reg['output_cap_bytes'],'128MiB output cap'
    try:
        configurations=[]
        for vi,view in enumerate(VIEWS):
            folder=f'results/E1126/v1/{view}';(R/folder).mkdir();allrows=records(view,manifest);observed_lines=defaultdict(list)
            for r in allrows:observed_lines[r['group']].append(''.join(render(r['stream'],r['cuts'])))
            observed=cohort(observed_lines);assert observed['primary_groups']==(42 if vi==0 else 44) and observed['single_line_groups']==1
            write(f'{folder}/observed.json',observed);model_results={}
            for mi,name in enumerate(MODELS):
                mf=f'{folder}/{name}';(R/mf).mkdir();generated=[defaultdict(list) for _ in range(39)];selection_counts=[]
                for fold in range(5):
                    fit,target=partition(allrows,fold);params=parameters(view,fold,fit,target)
                    engine=ContinuousGenerator(params['continuous']) if name=='CONTINUOUS' else ResetGenerator(params['word'],params['rho'],params['targets'])
                    ff=f'{mf}/fold{fold}';(R/ff).mkdir();accepted_fold=0;rejected_fold=0
                    for rep in range(39):
                        rng=random.Random(seed(vi,mi,fold,rep));batch=[];active=dict(configuration=view,model=name,fold=fold,rep=rep,records=batch)
                        for r in target:
                            active['current_source_index']=r['source_index']
                            attempts=accepted(engine,rng);line=attempts[-1];generated[rep][r['group']].append(line)
                            batch.append({**{k:r[k] for k in ('source_index','locus','page','group','fold')},'attempts':attempts})
                            completed+=1;attempts_count+=len(attempts);accepted_fold+=1;rejected_fold+=len(attempts)-1
                            if completed%25==0:budget()
                        gzwrite(f'{ff}/cohort_{rep}.json.gz',dict(configuration=view,model=name,fold=fold,rep=rep,seed=seed(vi,mi,fold,rep),
                            bindings=params['bindings'],records=batch,accepted=len(batch),rejected=sum(len(r['attempts'])-1 for r in batch)))
                        active=None;budget()
                    selection_counts.append(dict(fold=fold,accepted=accepted_fold,rejected=rejected_fold,acceptance_rate=accepted_fold/(accepted_fold+rejected_fold)))
                    write(f'{mf}/fold{fold}_complete.json',dict(accepted=accepted_fold,rejected=rejected_fold,seconds=time.monotonic()-start))
                    print(view,name,fold,'all39cohorts checkpointed',round(time.monotonic()-start,2),flush=True)
                cohorts=[];paths=[]
                for rep,data in enumerate(generated):
                    assert {g:len(ls) for g,ls in data.items()}=={g:len(ls) for g,ls in observed_lines.items()}
                    c=cohort(data);cohorts.append(c);p=f'{mf}/cohort_{rep}_statistics.json';write(p,c);paths.append(dict(path=p,sha256=sha(p)))
                value=comparison(observed,cohorts);value.update(cohort_statistics=paths,selection_counts=selection_counts);write(f'{mf}/summary.json',value);model_results[name]=value
            configuration=dict(configuration=view,observed_path=f'{folder}/observed.json',observed_sha256=sha(f'{folder}/observed.json'),models=model_results)
            write(f'{folder}/summary.json',configuration);configurations.append(configuration)
        outcomes={m:both_views([c['models'][m] for c in configurations]) for m in MODELS}
        write('results/E1126/v1/summary.json',dict(model_results=outcomes,configurations=configurations));budget()
        write('results/E1126/v1/complete.json',dict(complete=True,model_results=outcomes,accepted_lines=completed,total_attempts=attempts_count,seconds=time.monotonic()-start))
        write('results/E1126/production_output_freeze.json',dict(bindings={p.relative_to(R).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in out.rglob('*') if p.is_file()}))
        print('E1126 production COMPLETE',outcomes,completed,attempts_count,round(time.monotonic()-start,2),flush=True)
    except BaseException as error:
        if active is not None:
            if isinstance(error,LineCensor):active['censor']=error.record()
            gzwrite('results/E1126/v1/original_active_partial.json.gz',active)
        write('results/E1126/v1/FAILED.json',dict(type=type(error).__name__,message=str(error),outcome='UNASSESSABLE',accepted_lines=completed,total_attempts=attempts_count,
            seconds=time.monotonic()-start,original_partial=True));raise
if __name__=='__main__':main()
