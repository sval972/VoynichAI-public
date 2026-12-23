from pathlib import Path
import sys,time,collections,random,io,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.length_profile_scheduler import propose_length_profile
p=load('data/metadata/E647_preregistration.json');code=load('data/metadata/E647_code_freeze.json')
for d in [p,code]:verify_bindings(d['bindings'])
out=Path('results/E647/v1');out.mkdir(parents=True,exist_ok=False);(out/'batches').mkdir();stream=io.StringIO();tr=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromNames(code['test_modules']));(out/'fixtures.txt').write_text(stream.getvalue(),encoding='utf8');assert tr.wasSuccessful() and tr.testsRun==code['fixtures'];start=time.monotonic();n=q=0;batch=[];paths=[];counts=collections.Counter();truth=[]
def cases():
    i=0
    for path in load('results/E646/v1/summary.json')['batches']:
        for c in read(path):
            if c['kind']!='ORIGINAL_E598':continue
            u=c['spec']['unit_inventory'];theta=[1+((i>>j)&1) for j in range(3)]
            yield dict(case_id=c['case_id'],kind='SMALL',units=u,groups=c['original_unbound_groups'],queries=[[],[[[x,ell] for x,ell in zip(u,theta)]],[[[u[0],1]]],[[]]])
            i+=1
    rng=random.Random(647)
    for i in range(2000):
        M=[23,26,27,37][i%4];u=list(range(M));theta=[rng.choice([1,2]) for _ in u];negative=i%2==1
        def row(xs,ls):return [[x,chr(0xe000+x)*ell] for x,ell in zip(xs,ls)]
        if negative:groups=[[row([0],[1])],[row([0],[2])]]
        else:
            groups=[]
            for gi in range(rng.randint(3,10)):
                xs=sorted(rng.sample(u,rng.randint(1,8)));groups.append([row(xs,[theta[x] for x in xs]),row(xs,[rng.choice([1,2]) for _ in xs])])
        cid='SCALE_'+str(i).zfill(4);truth.append(dict(case_id=cid,expected='IMPOSSIBLE' if negative else 'POSSIBLE',profile=None if negative else theta));yield dict(case_id=cid,kind='SCALE',units=u,groups=groups,queries=[[]])
def flush():
    if not batch:return
    path=out/'batches'/('batch_'+str(len(paths)).zfill(3)+'.jsonl.gz');savegz(path,batch);batch.clear();paths.append(path.as_posix());dump(out/'progress.json',dict(cases=n,queries=q,counts=dict(counts),seconds=time.monotonic()-start));print(dict(cases=n,queries=q),flush=True)
for c in cases():
    if time.monotonic()-start>=p['producer_seconds'] or Path(p['stop_marker']).exists():break
    results=[]
    for exclusions in c['queries']:
        r=propose_length_profile(c['units'],c['groups'],exclusions);results.append(r);q+=1;counts[r['status']]+=1
    batch.append(dict(**c,results=results));n+=1
    if n%250==0:flush()
flush();savegz(out/'scale_truth_AUDIT_ONLY.jsonl.gz',truth);assert sum(f.stat().st_size for f in out.rglob('*') if f.is_file())<p['max_artifact_bytes'];dump(out/'summary.json',dict(status='COMPLETE_EXECUTION' if q==p['total_queries'] else 'CENSORED',cases=n,queries=q,counts=dict(counts),batches=paths,fixtures=tr.testsRun,no_native_or_real_controls=True,seconds=time.monotonic()-start))
