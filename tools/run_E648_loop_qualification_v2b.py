from pathlib import Path
import sys,time,collections,io,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.proof_guided_length_search_v2 import search_length_profiles
for n in ['preregistration','code_freeze','budget_v2_freeze']:verify_bindings(load('data/metadata/E648_'+n+'.json')['bindings'])
code=load('data/metadata/E648_budget_v2_freeze.json');out=Path('results/E648/v1/QUALIFICATION_V2');out.mkdir(parents=True,exist_ok=False);(out/'batches').mkdir();stream=io.StringIO();tr=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromNames(code['test_modules']));(out/'fixtures.txt').write_text(stream.getvalue(),encoding='utf8');assert tr.wasSuccessful() and tr.testsRun==code['fixtures'];start=time.monotonic();n=0;counts=collections.Counter();batch=[];paths=[]
def flush():
    if not batch:return
    path=out/'batches'/('batch_'+str(len(paths)).zfill(3)+'.jsonl.gz');savegz(path,batch);paths.append(path.as_posix());batch.clear();dump(out/'progress.json',dict(cases=n,counts=dict(counts),seconds=time.monotonic()-start));print(dict(cases=n),flush=True)
for path in load('results/E646/v1/summary.json')['batches']:
    for c in read(path):
        if c['kind']!='ORIGINAL_E598':continue
        if time.monotonic()-start>=1200 or Path('cache/E648_STOP_AFTER_CURRENT_CASE').exists():break
        s=c['spec'];r=search_length_profiles(s['unit_inventory'],s['atom_alphabet'],c['original_unbound_groups']);expected='POSSIBLE' if any(q['result']['status']=='POSSIBLE' for q in c['profiles']) else 'IMPOSSIBLE';assert r['status']==expected,(c['case_id'],r['status'],expected);batch.append(dict(case_id=c['case_id'],result=r));n+=1;counts[r['status']]+=1
        if n%250==0:flush()
flush();dump(out/'summary.json',dict(status='COMPLETE_EXECUTION' if n==8696 else 'CENSORED',cases=n,counts=dict(counts),batches=paths,fixtures=tr.testsRun,seconds=time.monotonic()-start));assert sum(f.stat().st_size for f in out.rglob('*') if f.is_file())<1073741824
