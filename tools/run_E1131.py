"""First proper free WORDextent cohorts, no actual count/length/spelling oracle."""
import sys,time,json,gzip,hashlib,unittest,platform
from pathlib import Path
from datetime import datetime,timezone
from collections import defaultdict
import numpy as np
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1131_inputs import load,gz,sha,verify,records,inputs,named,seed,MODELS,VIEWS
from src.statistics.word_budget_sampling import ConditionalWordSampler,draw_k,BudgetCensor
from src.statistics.continuous_line import render
from src.statistics.cross_line_collision import cohort,comparison,both_views
BYTES=0
def save(p,b):
    global BYTES
    with (R/p).open('xb') as f:f.write(b)
    if p.startswith('results/E1131/'):BYTES+=len(b)
def write(p,x):save(p,(json.dumps(x,indent=2)+'\n').encode())
def gzwrite(p,x):save(p,gzip.compress(json.dumps(x,separators=(',',':')).encode(),mtime=0))
def main():
    start=time.monotonic();reg=load('data/metadata/E1131_preregistration.json');verify(reg);assert load('data/metadata/E1131_qualification.json')['feasible']
    tests=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_word_budget_sampling.py'));assert tests.wasSuccessful()
    paths=['src/statistics/word_budget_sampling.py','tools/E1131_inputs.py','tools/E1131_sampling_oracle.py','tools/run_E1131.py','tools/audit_E1131.py','tools/qualify_E1131.py','tests/test_word_budget_sampling.py','tools/E1126_collision_oracle.py','data/metadata/E1131_qualification.json']
    write('data/metadata/E1131_code_freeze.json',dict(utc=datetime.now(timezone.utc).isoformat(),before_native_draws=True,tests=tests.testsRun,bindings={p:sha(p) for p in paths}))
    out=R/'results/E1131/v1';out.mkdir(parents=True,exist_ok=False);completed=0;checkpoints=0;active=None
    write('results/E1131/v1/started.json',dict(utc=datetime.now(timezone.utc).isoformat(),numpy=np.__version__,python=platform.python_version(),executable=sys.executable,all_counts_spellings_lengths_generated=True))
    def budget():
        assert time.monotonic()-start<reg['phase_seconds'],'900second phasecap'
        assert BYTES<reg['output_cap_bytes'],'128MiBoutputcap'
    try:
        configs=[]
        for vi,view in enumerate(VIEWS):
            folder=f'results/E1131/v1/{view}';(R/folder).mkdir();rows=records(view,load('results/E1122/manifest.json'));observed_lines=defaultdict(list)
            for r in rows:observed_lines[r['group']].append(''.join(render(r['stream'],r['cuts'])))
            observed=cohort(observed_lines);old=named(f'results/E1126/v1/{view}/observed.json',load('results/E1126/manifest.json'));assert observed==old
            write(f'{folder}/observed.json',observed);generated={m:[defaultdict(list) for _ in range(39)] for m in MODELS};max_density=0.;max_transition=0.
            for fold in range(5):
                spec=inputs(view,fold,rows);engine=ConditionalWordSampler(spec['snapshot']);g=engine.g;kernel=spec['kernel']
                assert abs(float(engine.first@engine.absorb[:g,0])-kernel['t0'])<=1e-11
                assert float(np.max(np.abs(engine.absorb[g:2*g,1:]-np.array(kernel['B']))))<=1e-11
                for mi,model in enumerate(MODELS):
                    ff=f'{folder}/{model}/fold{fold}';(R/ff).mkdir(parents=True)
                    for rep in range(39):
                        rng=np.random.Generator(np.random.PCG64(seed(vi,mi,fold,rep)));batch=[];active=dict(configuration=view,model=model,fold=fold,rep=rep,records=batch)
                        for group,rs in spec['groups'].items():
                            shared=float(rng.gamma(2.,spec['mu']/2)) if model=='SHARED_WORD' else None
                            for r in rs:
                                active.update(current_identity=r,shared_lambda=shared,rng_state_before_count=rng.bit_generator.state)
                                lam,k=draw_k(rng,spec['mu'],shared);active.update(lambda_draw=lam,sampled_k=k,rng_state_before_spelling=rng.bit_generator.state)
                                x=engine.sample(rng,k);residual=abs(x['conditional_log_probability']-engine.log_probability(x['line'],k));assert residual<=1e-8
                                max_density=max(max_density,residual);batch.append(dict(**r,lambda_draw=lam,**x));generated[model][rep][group].append(x['line']);completed+=1
                                if completed%100==0:budget()
                        gzwrite(f'{ff}/cohort_{rep}.json.gz',dict(configuration=view,model=model,fold=fold,rep=rep,seed=seed(vi,mi,fold,rep),mu=spec['mu_exact'],bindings=spec['bindings'],records=batch,rng_state_after=rng.bit_generator.state));checkpoints+=1;active=None;budget()
                    print(view,model,'fold',fold,'all39checkpointed',round(time.monotonic()-start,2),flush=True)
                max_transition=max(max_transition,engine.max_transition_residual)
            models={}
            for m in MODELS:
                cohorts=[]
                for rep,lines in enumerate(generated[m]):
                    assert {g:len(ls) for g,ls in lines.items()}=={g:len(ls) for g,ls in observed_lines.items()}
                    c=cohort(lines);write(f'{folder}/{m}/cohort_{rep}_statistics.json',c);cohorts.append(c)
                models[m]=comparison(observed,cohorts)
            result=dict(configuration=view,models=models,max_conditional_density_residual=max_density,max_transition_residual=max_transition,original_CONT_comparison=named(f'results/E1126/v1/{view}/CONTINUOUS/summary.json',load('results/E1126/manifest.json')))
            write(f'{folder}/summary.json',result);configs.append(result);budget()
        outcomes={m:both_views([c['models'][m] for c in configs]) for m in MODELS}
        write('results/E1131/v1/summary.json',dict(model_results=outcomes,configurations=configs));write('results/E1131/v1/complete.json',dict(complete=True,outcomes=outcomes,completed_lines=completed,checkpoints=checkpoints,seconds=time.monotonic()-start,output_bytes=BYTES));budget()
        write('results/E1131/production_output_freeze.json',dict(bindings={p.relative_to(R).as_posix():sha(p.relative_to(R)) for p in out.rglob('*') if p.is_file()}));print('E1131complete',outcomes,completed,checkpoints,round(time.monotonic()-start,2),flush=True)
    except BaseException as e:
        if active:
            active['error_record']=e.record() if isinstance(e,BudgetCensor) else dict(type=type(e).__name__,message=str(e));gzwrite('results/E1131/v1/original_active_partial.json.gz',active)
        write('results/E1131/v1/FAILED.json',dict(type=type(e).__name__,message=str(e),completed_lines=completed,checkpoints=checkpoints,seconds=time.monotonic()-start,original_partial=True));raise
if __name__=='__main__':main()
