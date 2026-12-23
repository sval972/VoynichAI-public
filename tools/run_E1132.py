"""First explicit observed-K conditional spelling cohorts; NOT free generation."""
import sys,time,json,gzip,unittest,platform
from pathlib import Path
from datetime import datetime,timezone
from collections import defaultdict
import numpy as np
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1132_inputs import load,gz,sha,verify,records,inputs,named,VIEWS,provided_groups,fixed_denominators,seed
from src.statistics.word_budget_sampling import ConditionalWordSampler,BudgetCensor
from src.statistics.continuous_line import render
from src.statistics.cross_line_collision import cohort,comparison,both_views
BYTES=0
def save(p,b):
    global BYTES
    with (R/p).open('xb') as f:f.write(b)
    if p.startswith('results/E1132/'):BYTES+=len(b)
def write(p,x):save(p,(json.dumps(x,indent=2)+'\n').encode())
def gzwrite(p,x):save(p,gzip.compress(json.dumps(x,separators=(',',':')).encode(),mtime=0))
def main():
    start=time.monotonic();reg=load('data/metadata/E1132_preregistration.json');verify(reg);assert load('data/metadata/E1131_qualification.json')['feasible']
    tests=[]
    for pattern in ('test_word_budget_sampling.py','test_count_given_recurrence.py'):
        result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern=pattern));assert result.wasSuccessful();tests.append(result.testsRun)
    paths=['tools/E1132_inputs.py','tools/run_E1132.py','tools/audit_E1132.py','tests/test_count_given_recurrence.py']
    write('data/metadata/E1132_code_freeze.json',dict(utc=datetime.now(timezone.utc).isoformat(),before_native_conditional_cohorts=True,tests=sum(tests),bindings={p:sha(p) for p in paths}))
    out=R/'results/E1132/v1';out.mkdir(parents=True,exist_ok=False);completed=0;checkpoints=0;active=None
    write('results/E1132/v1/started.json',dict(utc=datetime.now(timezone.utc).isoformat(),provided_word_counts=True,complete_free_generation=False,numpy=np.__version__,python=platform.python_version()))
    def budget():
        assert time.monotonic()-start<reg['phase_seconds'],'900secondphasecap';assert BYTES<reg['output_cap_bytes'],'128MiBoutputcap'
    try:
        configs=[]
        for vi,view in enumerate(VIEWS):
            folder=f'results/E1132/v1/{view}';(R/folder).mkdir();rows=records(view,load('results/E1122/manifest.json'));observed_lines=defaultdict(list)
            for r in rows:observed_lines[r['group']].append(''.join(render(r['stream'],r['cuts'])))
            observed=cohort(observed_lines);old=named(f'results/E1131/v1/{view}/observed.json',load('results/E1131/manifest.json'));assert observed==old
            write(f'{folder}/observed.json',observed);generated=[defaultdict(list) for _ in range(39)];maxdensity=0.;maxtransition=0.
            for fold in range(5):
                spec=inputs(view,fold,rows);groups=provided_groups(spec['groups'],rows);engine=ConditionalWordSampler(spec['snapshot']);ff=f'{folder}/fold{fold}';(R/ff).mkdir()
                for rep in range(39):
                    rng=np.random.Generator(np.random.PCG64(seed(vi,fold,rep)));batch=[];active=dict(configuration=view,fold=fold,rep=rep,records=batch,provided_word_counts=True,complete_free_generation=False)
                    for group,rs in groups.items():
                        for r in rs:
                            k=r['provided_word_count'];active.update(current_identity=r,rng_state_before_spelling=rng.bit_generator.state);x=engine.sample(rng,k);assert x.pop('k')==k
                            residual=abs(x['conditional_log_probability']-engine.log_probability(x['line'],k));assert residual<=1e-8;maxdensity=max(maxdensity,residual)
                            batch.append(dict(**r,**x));generated[rep][group].append(x['line']);completed+=1
                            if completed%100==0:budget()
                    gzwrite(f'{ff}/cohort_{rep}.json.gz',dict(configuration=view,fold=fold,rep=rep,seed=seed(vi,fold,rep),provided_word_counts=True,complete_free_generation=False,bindings=spec['bindings'],records=batch,rng_state_after=rng.bit_generator.state));checkpoints+=1;active=None;budget()
                maxtransition=max(maxtransition,engine.max_transition_residual);print(view,fold,'all39conditionalcohorts checkpointed',round(time.monotonic()-start,2),flush=True)
            cs=[]
            for rep,lines in enumerate(generated):
                c=cohort(lines);fixed_denominators(observed,c);write(f'{folder}/cohort_{rep}_statistics.json',c);cs.append(c)
            result=dict(configuration=view,provided_word_counts=True,complete_free_generation=False,comparison=comparison(observed,cs),max_conditional_density_residual=maxdensity,max_transition_residual=maxtransition,every_group_count_denominator_fixed=True)
            write(f'{folder}/summary.json',result);configs.append(result);budget()
        outcome=both_views([c['comparison'] for c in configs]);write('results/E1132/v1/summary.json',dict(outcome=outcome,provided_word_counts=True,complete_free_generation=False,configurations=configs));write('results/E1132/v1/complete.json',dict(complete=True,outcome=outcome,provided_word_counts=True,complete_free_generation=False,completed_lines=completed,checkpoints=checkpoints,seconds=time.monotonic()-start,output_bytes=BYTES));budget()
        write('results/E1132/production_output_freeze.json',dict(bindings={p.relative_to(R).as_posix():sha(p.relative_to(R)) for p in out.rglob('*') if p.is_file()}));print('E1132complete',outcome,completed,checkpoints,round(time.monotonic()-start,2),flush=True)
    except BaseException as e:
        if active:
            active['error_record']=e.record() if isinstance(e,BudgetCensor) else dict(type=type(e).__name__,message=str(e));gzwrite('results/E1132/v1/original_active_partial.json.gz',active)
        write('results/E1132/v1/FAILED.json',dict(type=type(e).__name__,message=str(e),completed_lines=completed,checkpoints=checkpoints,seconds=time.monotonic()-start,original_partial=True));raise
if __name__=='__main__':main()
