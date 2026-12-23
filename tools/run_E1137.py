"""First local-composition support gate and, if eligible, frozen39cohorts."""
import sys,time,random,unittest
from pathlib import Path
from collections import defaultdict
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1137_io import load,sha,verify,inputs,identity,gate,seed,save,VIEWS,fixed
from src.statistics.local_typeclass import LocalTypeclass
from src.statistics.cross_line_collision import cohort,comparison,both_views

def main():
    start=time.monotonic();reg=load('data/metadata/E1137_preregistration.json');verify(reg);q=load('data/metadata/E1137_qualification_v2.json');verify(q);assert q['feasible'] and q['synthetic_symbols']==45
    tests=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_local_typeclass.py'));assert tests.wasSuccessful()
    paths=['src/statistics/local_typeclass.py','tools/E1137_io.py','tools/E1137_typeclass_oracle.py','tools/run_E1137.py','tools/audit_E1137.py','tools/qualify_E1137.py','tools/qualify_E1137_v2.py','tests/test_local_typeclass.py','data/metadata/E1137_qualification_v2.json']
    save('data/metadata/E1137_code_freeze.json',dict(utc=datetime.now(timezone.utc).isoformat(),before_native=True,tests=tests.testsRun,bindings={p:sha(p) for p in paths}))
    out=R/'results/E1137/v1';out.mkdir(parents=True,exist_ok=False);nbytes=0;completed=0;checkpoints=0;active=None
    def write(p,x,compressed=False):
        nonlocal nbytes
        nbytes+=save(p,x,compressed);assert nbytes<reg['output_cap_bytes']
    def budget():assert time.monotonic()-start<reg['phase_seconds'],'900secondphasecap'
    write('results/E1137/v1/started.json',dict(utc=datetime.now(timezone.utc).isoformat(),conditional_local_composition=True,complete_free_generation=False))
    def freeze():save('results/E1137/production_output_freeze.json',dict(bindings={p.relative_to(R).as_posix():sha(p.relative_to(R)) for p in out.rglob('*') if p.is_file()}))
    try:
        prepared={};gates={}
        for view in VIEWS:
            folder=f'results/E1137/v1/{view}';(R/folder).mkdir();rows=inputs(view);plans=[];support=[]
            for r in rows:
                p=LocalTypeclass(r['original_line']);plans.append((r,p));support.append(dict(**identity(r),bindings=r['bindings'],support=p.mobility(),trees=p.trees,labelled_trails=p.labelled,parallel_lifts=p.lifts));budget()
            prepared[view]=plans;gates[view]=gate(support);write(f'{folder}/support.json',dict(configuration=view,records=support,gate=gates[view],effects_not_computed=True));print(view,'support',gates[view],round(time.monotonic()-start,2),flush=True)
        write('results/E1137/v1/readiness.json',gates)
        if not all(x['passes'] for x in gates.values()):
            write('results/E1137/v1/complete.json',dict(complete=True,outcome='UNASSESSABLE_SUPPORT',random_cohorts_absent=True,effects_absent=True,seconds=time.monotonic()-start));freeze();return
        configs=[]
        for vi,view in enumerate(VIEWS):
            folder=f'results/E1137/v1/{view}';plans=prepared[view];original=defaultdict(list)
            for r,_ in plans:original[r['group']].append(r['original_line'])
            observed=cohort(original);assert observed==load(f'results/E1126/v1/{view}/observed.json');write(f'{folder}/observed.json',observed);generated=[defaultdict(list) for _ in range(39)]
            for fold in range(5):
                ff=f'{folder}/fold{fold}';(R/ff).mkdir();target=[(r,p) for r,p in plans if r['fold']==fold]
                for rep in range(39):
                    rng=random.Random(seed(vi,fold,rep));batch=[];active=dict(configuration=view,fold=fold,rep=rep,records=batch)
                    for r,p in target:
                        active.update(current_source_index=r['source_index'],rng_before=rng.getstate());x=p.sample(rng);assert CounterCheck(r['original_line'],x['line']);batch.append(dict(**identity(r),bindings=r['bindings'],**x));generated[rep][r['group']].append(x['line']);completed+=1
                        if completed%100==0:budget()
                    write(f'{ff}/cohort_{rep}.json.gz',dict(configuration=view,fold=fold,rep=rep,seed=seed(vi,fold,rep),conditional_local_composition=True,records=batch,rng_state_after=rng.getstate()),True);checkpoints+=1;active=None;budget()
                print(view,'fold',fold,'all39cohorts',round(time.monotonic()-start,2),flush=True)
            cs=[]
            for rep,lines in enumerate(generated):
                c=cohort(lines);fixed(observed,c);write(f'{folder}/cohort_{rep}_statistics.json',c);cs.append(c)
            z=dict(configuration=view,**comparison(observed,cs));write(f'{folder}/summary.json',z);configs.append(z)
        outcome=both_views(configs);write('results/E1137/v1/summary.json',dict(outcome=outcome,configurations=configs,conditional_local_composition=True,complete_free_generation=False));write('results/E1137/v1/complete.json',dict(complete=True,outcome=outcome,completed_lines=completed,checkpoints=checkpoints,seconds=time.monotonic()-start,output_bytes=nbytes));budget();freeze();print('E1137complete',outcome,completed,checkpoints,round(time.monotonic()-start,2),flush=True)
    except BaseException as e:
        if active:active.update(error=dict(type=type(e).__name__,message=str(e)));write('results/E1137/v1/original_active_partial.json.gz',active,True)
        write('results/E1137/v1/FAILED.json',dict(type=type(e).__name__,message=str(e),completed_lines=completed,checkpoints=checkpoints,seconds=time.monotonic()-start,original_partial=True));raise

def CounterCheck(a,b):
    from collections import Counter
    return Counter(a)==Counter(b) and len(a.split(' '))==len(b.split(' ')) and '  ' not in b and not b.startswith(' ') and not b.endswith(' ')
if __name__=='__main__':main()
