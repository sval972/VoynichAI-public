"""Fresh free GLOBAL/SYM paired cohorts for one positional statistic only."""
import sys,time,random,unittest
from pathlib import Path
from collections import defaultdict,Counter
from datetime import datetime,timezone
import numpy as np
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1141_io import load,sha,verify,inputs,identity,spec,seeds,VIEWS,save
from src.statistics.word_budget_sampling import ConditionalWordSampler,draw_k,BudgetCensor
from src.statistics.free_positional_adequacy import position,permute,cohort,compare,decision

def main():
    start=time.monotonic();reg=load('data/metadata/E1141_preregistration.json');verify(reg);assert load('data/metadata/E1141_qualification.json')['feasible'];suite=unittest.TestSuite()
    for pattern in ('test_word_budget_sampling.py','test_free_positional_adequacy.py'):suite.addTests(unittest.defaultTestLoader.discover('tests',pattern=pattern))
    tests=unittest.TextTestRunner(verbosity=2).run(suite);assert tests.wasSuccessful();paths=['src/statistics/free_positional_adequacy.py','tools/E1141_io.py','tools/run_E1141.py','tools/audit_E1141.py','tools/qualify_E1141.py','tests/test_free_positional_adequacy.py','data/metadata/E1141_qualification.json','tools/E1136_inputs.py','tools/E1137_io.py'];save('data/metadata/E1141_code_freeze.json',dict(utc=datetime.now(timezone.utc).isoformat(),before_fresh_native=True,tests=tests.testsRun,bindings={p:sha(p) for p in paths}));out=R/'results/E1141/v1';out.mkdir(parents=True,exist_ok=False);nbytes=0;completed=0;checkpoints=0;active=None;maxdensity=0.;maxmass=0.
    def write(p,x,compressed=False):
        nonlocal nbytes
        nbytes+=save(p,x,compressed);assert nbytes<reg['output_cap_bytes']
    def budget():assert time.monotonic()-start<reg['phase_seconds'],'900secondphasecap'
    write('results/E1141/v1/started.json',dict(utc=datetime.now(timezone.utc).isoformat(),complete_free_BASE_generation=True,SYM='uniform generated-word postprocessing',actual_words_lengths_counts_not_given=True,old_generated_body_reads=0,newfit=False))
    try:
        configs=[]
        for vi,view in enumerate(VIEWS):
            folder=f'results/E1141/v1/{view}';(R/folder).mkdir();rows=inputs(view);actual=defaultdict(list);observedrecords=[]
            for r in rows:
                z=position(r['original_line']);actual[r['group']].append(z);observedrecords.append(dict(**identity(r),bindings=r['bindings'],position=z))
            observed=cohort(actual);write(f'{folder}/observed.json',observed);write(f'{folder}/observed_records.json.gz',observedrecords,True);generated={m:[defaultdict(list) for _ in range(39)] for m in ('BASE','SYM')}
            for f in range(5):
                sp=spec(view,f,rows);engine=ConditionalWordSampler(sp['snapshot']);g=engine.g;assert abs(float(engine.first@engine.absorb[:g,0])-sp['kernel']['t0'])<=1e-11;assert float(np.max(np.abs(engine.absorb[g:2*g,1:]-np.array(sp['kernel']['B']))))<=1e-11;ff=f'{folder}/fold{f}';(R/ff).mkdir()
                for rep in range(39):
                    bs,ss=seeds(vi,f,rep);rng=np.random.Generator(np.random.PCG64(bs));srng=random.Random(ss);batch=[];group_lambdas={};active=dict(configuration=view,fold=f,rep=rep,records=batch)
                    for group,identities in sp['groups'].items():
                        shared=float(rng.gamma(2.,sp['mu']/2));group_lambdas[group]=shared
                        for r in identities:
                            active.update(current_identity=r,shared_lambda=shared,rng_before_count=rng.bit_generator.state,SYM_rng_before=srng.getstate());lam,K=draw_k(rng,sp['mu'],shared);active.update(sampled_K=K,rng_before_spelling=rng.bit_generator.state);x=engine.sample(rng,K);dr=abs(x['conditional_log_probability']-engine.log_probability(x['line'],K));maxdensity=max(maxdensity,dr);assert dr<=1e-8;new,order=permute(x['line'],srng);a=position(x['line']);b=position(new);assert (a['words'],a['glyphs'])==(b['words'],b['glyphs']) and Counter(x['line'].split(' '))==Counter(new.split(' '));batch.append(dict(**r,source_bindings=sp['source_bindings'][r['source_index']],lambda_draw=lam,BASE=x,SYM_line=new,permutation=order,BASE_position=a,SYM_position=b));generated['BASE'][rep][group].append(a);generated['SYM'][rep][group].append(b);completed+=1
                            if completed%100==0:budget()
                    write(f'{ff}/cohort_{rep}.json.gz',dict(configuration=view,fold=f,rep=rep,BASE_seed=bs,SYM_seed=ss,mu=sp['mu_exact'],bindings=sp['bindings'],group_lambdas=group_lambdas,records=batch,BASE_rng_state_after=rng.bit_generator.state,SYM_rng_state_after=srng.getstate()),True);checkpoints+=1;active=None;budget()
                maxmass=max(maxmass,engine.max_transition_residual);print(view,f,'all39fresh positionalpairs saved',round(time.monotonic()-start,2),flush=True)
            models={}
            for model in ('BASE','SYM'):
                cs=[]
                for rep,lines in enumerate(generated[model]):
                    assert {g:len(rs) for g,rs in lines.items()}=={g:len(rs) for g,rs in actual.items()};c=cohort(lines);write(f'{folder}/{model}_cohort_{rep}_statistics.json',c);cs.append(c)
                models[model]=compare(observed,cs)
            result=dict(configuration=view,models=models,median_difference=models['BASE']['D']['median']-models['SYM']['D']['median']);write(f'{folder}/summary.json',result);configs.append(models)
        outcome=decision(configs);write('results/E1141/v1/summary.json',dict(outcome=outcome,configurations=configs,complete_free_BASE_generation=True,not_likelihood_comparison=True));write('results/E1141/v1/complete.json',dict(complete=True,outcome=outcome,seconds=time.monotonic()-start,paired_lines=completed,checkpoints=checkpoints,max_conditional_density_residual=maxdensity,max_transition_residual=maxmass,output_bytes=nbytes));budget();save('results/E1141/production_output_freeze.json',dict(bindings={p.relative_to(R).as_posix():sha(p.relative_to(R)) for p in out.rglob('*') if p.is_file()}));print('E1141complete',outcome,completed,checkpoints,round(time.monotonic()-start,2),flush=True)
    except BaseException as e:
        if active:active['error']=e.record() if isinstance(e,BudgetCensor) else dict(type=type(e).__name__,message=str(e));write('results/E1141/v1/original_active_partial.json.gz',active,True)
        write('results/E1141/v1/FAILED.json',dict(type=type(e).__name__,message=str(e),paired_lines=completed,checkpoints=checkpoints,seconds=time.monotonic()-start,original_partial=True));raise
if __name__=='__main__':main()
