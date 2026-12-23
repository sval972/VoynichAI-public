from pathlib import Path
import sys,time,gzip,json,collections,io,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.finite_support_table_bitset_decision import decide_tables
p=load('data/metadata/E627_preregistration.json');verify_bindings(p['bindings']);out=Path('results/E627/v1');out.mkdir(parents=True,exist_ok=False);(out/'decision_batches').mkdir();start=time.monotonic();stream=io.StringIO();tr=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromNames(p['test_modules']));(out/'fixtures.stderr.txt').write_text(stream.getvalue(),encoding='utf8');assert tr.wasSuccessful() and tr.testsRun==19
def records(paths):
    for path in paths:
        with gzip.open(path,'rt',encoding='utf8') as f:
            for line in f:yield json.loads(line)
old=records(load('results/E618/v1/summary.json')['decision_batches']);batch=[];paths=[];counts=collections.Counter();n=0
def flush():
    if not batch:return
    path=out/'decision_batches'/('batch_'+str(len(paths)).zfill(4)+'.jsonl.gz');savegz(path,batch);paths.append(path.as_posix());batch.clear();dump(out/'progress.json',dict(processed=n,counts=dict(counts),seconds=time.monotonic()-start));print(dict(processed=n),flush=True)
for c,baseline in zip(records(['results/E618/v1/cases.jsonl.gz']),old):
    if time.monotonic()-start>=600 or Path(p['stop_marker']).exists():break
    assert c['case_id']==baseline['case_id'];r=decide_tables(**c['spec'],max_nodes=100000,max_states=100000,max_seconds=30)
    for field in ['status','witness','negative_certificate','nodes','states','original_domain','stop_reason']:assert r[field]==baseline['result'][field],(c['case_id'],field)
    batch.append(dict(case_id=c['case_id'],result=r));counts[r['status']]+=1;n+=1
    if len(batch)>=1000:flush()
flush();assert sum(x.stat().st_size for x in out.rglob('*') if x.is_file())<104857600;dump(out/'summary.json',dict(status='COMPLETE_EXECUTION' if n==69792 else 'CENSORED',processed=n,counts=dict(counts),decision_batches=paths,all_frozen_trajectory_fields_identical=True,fixtures=19,seconds=time.monotonic()-start,no_native_tables=True))
