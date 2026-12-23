"""Frozen support-first cross-line ordinal placement reference, derived TRAIN."""
import sys,time,json,gzip,random,unittest
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1134_inputs import load,sha,verify,inputs,VIEWS
from src.statistics.crossline_ordinal import frame,score,interpret
from src.statistics.literal_pair_allocation import allocated_indices
def write(p,x):
    with (R/p).open('x',encoding='utf-8') as f:json.dump(x,f,indent=2);f.write('\n')
def gzwrite(p,x):
    with (R/p).open('xb') as f:f.write(gzip.compress(json.dumps(x,separators=(',',':')).encode(),mtime=0))
def main():
    start=time.monotonic();reg=load('data/metadata/E1134_preregistration.json');verify(reg)
    tests=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_crossline_ordinal.py'));assert tests.wasSuccessful()
    paths=['src/statistics/crossline_ordinal.py','tools/E1134_inputs.py','tools/E1134_ordinal_oracle.py','tools/run_E1134.py','tools/audit_E1134.py','tests/test_crossline_ordinal.py','tools/E1124_inputs.py']
    write('data/metadata/E1134_code_freeze.json',dict(utc=datetime.now(timezone.utc).isoformat(),before_native_pair_support_and_effects=True,tests=tests.testsRun,bindings={p:sha(p) for p in paths}))
    out=R/'results/E1134/v1';out.mkdir(parents=True,exist_ok=False);completed=0;active=None
    write('results/E1134/v1/started.json',dict(utc=datetime.now(timezone.utc).isoformat(),inventory_and_lengths_fixed=True,physical_alignment=False))
    def budget():
        assert time.monotonic()-start<reg['phase_seconds'],'900secondphasecap';assert sum(p.stat().st_size for p in out.rglob('*') if p.is_file())<reg['output_cap_bytes'],'128MiBcap'
    try:
        frames={};readiness=[]
        for view in VIEWS:
            f=frame(*inputs(view));frames[view]=f;(out/view).mkdir();gzwrite(f'results/E1134/v1/{view}/frame.json.gz',f);readiness.append(dict(configuration=view,**f['readiness']));budget()
        write('results/E1134/v1/readiness.json',readiness)
        if not all(r['ready'] for r in readiness):summary=dict(outcome='UNASSESSABLE_SUPPORT',effect_score='NOT_RUN',allocations=0,readiness=readiness)
        else:
            configs=[]
            for vi,view in enumerate(VIEWS):
                f=frames[view];folder=f'results/E1134/v1/{view}';observed=score(f);write(f'{folder}/observed.json',observed);rng=random.Random(1134000+vi);nulls=[];active=dict(configuration=view,completed_draws=0)
                with (R/f'{folder}/allocations.jsonl.gz').open('xb') as raw,gzip.GzipFile(fileobj=raw,mode='wb',mtime=0) as stream:
                    for draw in range(999):
                        ids=allocated_indices(f['slots'],'line',rng);z=score(f,ids);nulls.append(z);stream.write((json.dumps(dict(draw=draw,donor_indices=ids,score=z),separators=(',',':'))+'\n').encode());completed+=1;active['completed_draws']=draw+1
                        if (draw+1)%100==0:stream.flush();write(f'{folder}/progress_{draw+1}.json',dict(draws=draw+1,seconds=time.monotonic()-start));budget();print(view,draw+1,'allocationscheckpointed',round(time.monotonic()-start,2),flush=True)
                result=interpret(f,observed,nulls);result['configuration']=view;write(f'{folder}/summary.json',result);configs.append(result);active=None;budget()
            summary=dict(outcome='CROSSLINE_ORDINAL_CONSTRAINT' if all(c['passed'] for c in configs) else 'ORDINAL_CRITERION_NOT_MET',configurations=configs,readiness=readiness,allocations=completed)
        write('results/E1134/v1/summary.json',summary);write('results/E1134/v1/complete.json',dict(complete=True,outcome=summary['outcome'],seconds=time.monotonic()-start,allocations=completed));budget()
        write('results/E1134/production_output_freeze.json',dict(bindings={p.relative_to(R).as_posix():sha(p.relative_to(R)) for p in out.rglob('*') if p.is_file()}));print('E1134complete',summary['outcome'],completed,round(time.monotonic()-start,2),flush=True)
    except BaseException as e:
        write('results/E1134/v1/FAILED.json',dict(type=type(e).__name__,message=str(e),original_partial=True,completed_allocations=completed,active=active,seconds=time.monotonic()-start));raise
if __name__=='__main__':main()
