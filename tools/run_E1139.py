"""First N/K-only conditional CONT spelling cohorts; actualcontent never input."""
import sys,time,random,unittest
from pathlib import Path
from collections import defaultdict
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1139_io import load,sha,verify,inputs,identity,fold_sources,amounts,seed,fixed,VIEWS,save
from src.statistics.eligible_line import FrozenRows
from src.statistics.amount_conditioned_lines import AmountBridge,AmountCensor
from src.statistics.cross_line_collision import cohort,comparison,both_views

def main():
    start=time.monotonic();reg=load('data/metadata/E1139_preregistration.json');verify(reg);qualification=load('data/metadata/E1139_qualification.json');assert qualification['feasible'] and qualification['maxN']==256 and qualification['maxK']==64
    tests=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_amount_conditioned_lines.py'));assert tests.wasSuccessful()
    paths=['src/statistics/amount_conditioned_lines.py','tools/E1139_amount_oracle.py','tools/E1139_io.py','tools/run_E1139.py','tools/audit_E1139.py','tools/qualify_E1139.py','tests/test_amount_conditioned_lines.py','data/metadata/E1139_qualification.json']
    save('data/metadata/E1139_code_freeze.json',dict(utc=datetime.now(timezone.utc).isoformat(),before_native=True,tests=tests.testsRun,bindings={p:sha(p) for p in paths}));out=R/'results/E1139/v1';out.mkdir(parents=True,exist_ok=False);nbytes=0;completed=0;checkpoints=0;active=None;maxdensity=0.;maxmass=0.
    def write(p,x,compressed=False):
        nonlocal nbytes
        nbytes+=save(p,x,compressed);assert nbytes<reg['output_cap_bytes']
    def budget():assert time.monotonic()-start<reg['phase_seconds'],'900secondphasecap'
    write('results/E1139/v1/started.json',dict(utc=datetime.now(timezone.utc).isoformat(),provided_N_and_K_only=True,complete_free_generation=False,newfit=False))
    try:
        configs=[]
        for vi,view in enumerate(VIEWS):
            folder=f'results/E1139/v1/{view}';(R/folder).mkdir();rows=inputs(view);original=defaultdict(list)
            for r in rows:amounts(r);original[r['group']].append(r['original_line'])
            observed=cohort(original);op=f'results/E1126/v1/{view}/observed.json';assert sha(op)==load('results/E1126/manifest.json')['bindings'][op];assert observed==load(op);write(f'{folder}/observed.json',observed);generated=[defaultdict(list) for _ in range(39)]
            for f in range(5):
                snapshot,target=fold_sources(view,f,rows);law=FrozenRows(snapshot);maxN=max(amounts(r)[0] for r,b in target);maxK=max(amounts(r)[1] for r,b in target);engine=AmountBridge(law,maxN,maxK);ff=f'{folder}/fold{f}';(R/ff).mkdir();write(f'{ff}/kernel_receipt.json',dict(max_provided_N=maxN,max_provided_K=maxK,shape=list(engine.F.shape),conditional_law='CONT givenN,K',model_bindings=target[0][1]));budget()
                for rep in range(39):
                    rng=random.Random(seed(vi,f,rep));batch=[];active=dict(configuration=view,fold=f,rep=rep,records=batch,provided_N_and_K_only=True)
                    for r,bindings in target:
                        N,K=amounts(r);active.update(current_source_index=r['source_index'],provided_N=N,provided_K=K,rng_before=rng.getstate());x=engine.sample(rng,N,K);batch.append(dict(**identity(r),bindings=bindings,**x));generated[rep][r['group']].append(x['line']);completed+=1;maxdensity=max(maxdensity,x['trace_residual']);maxmass=max(maxmass,x['max_transition_mass_residual'])
                        if completed%100==0:budget()
                    write(f'{ff}/cohort_{rep}.json.gz',dict(configuration=view,fold=f,rep=rep,seed=seed(vi,f,rep),provided_N_and_K_only=True,complete_free_generation=False,records=batch,rng_state_after=rng.getstate()),True);checkpoints+=1;active=None;budget()
                print(view,f,'all39N/Kgiven cohorts saved',round(time.monotonic()-start,2),flush=True)
            cs=[]
            for rep,lines in enumerate(generated):
                c=cohort(lines);fixed(observed,c);write(f'{folder}/cohort_{rep}_statistics.json',c);cs.append(c)
            z=dict(configuration=view,**comparison(observed,cs));write(f'{folder}/summary.json',z);configs.append(z)
        outcome=both_views(configs);write('results/E1139/v1/summary.json',dict(outcome=outcome,configurations=configs,provided_N_and_K_only=True,complete_free_generation=False));write('results/E1139/v1/complete.json',dict(complete=True,outcome=outcome,seconds=time.monotonic()-start,completed_lines=completed,checkpoints=checkpoints,output_bytes=nbytes,max_density_trace_residual=maxdensity,max_transition_mass_residual=maxmass));budget();save('results/E1139/production_output_freeze.json',dict(bindings={p.relative_to(R).as_posix():sha(p.relative_to(R)) for p in out.rglob('*') if p.is_file()}));print('E1139complete',outcome,completed,checkpoints,round(time.monotonic()-start,2),flush=True)
    except BaseException as e:
        if active:active['error']=e.record() if isinstance(e,AmountCensor) else dict(type=type(e).__name__,message=str(e));write('results/E1139/v1/original_active_partial.json.gz',active,True)
        write('results/E1139/v1/FAILED.json',dict(type=type(e).__name__,message=str(e),completed_lines=completed,checkpoints=checkpoints,seconds=time.monotonic()-start,original_partial=True));raise
if __name__=='__main__':main()
