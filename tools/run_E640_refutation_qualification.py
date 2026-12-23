from pathlib import Path
import sys,time,gzip,json,collections,io,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.finite_support_table_refutation_decision import decide_tables
p=load('data/metadata/E640_preregistration.json');code=load('data/metadata/E640_code_freeze.json');verify_bindings(p['bindings']);verify_bindings(code['bindings']);out=Path('results/E640/v1');out.mkdir(parents=True,exist_ok=False);(out/'decision_batches').mkdir();start=time.monotonic();stream=io.StringIO();tr=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromNames(code['test_modules']));(out/'fixtures.txt').write_text(stream.getvalue(),encoding='utf8');assert tr.wasSuccessful() and tr.testsRun==code['fixtures'];batch=[];paths=[];counts=collections.Counter();n=proofs=proofnodes=0
def records(paths):
    for path in paths:
        with gzip.open(path,'rt',encoding='utf8') as f:
            for line in f:yield json.loads(line)
def flush():
    if not batch:return
    path=out/'decision_batches'/('batch_'+str(len(paths)).zfill(4)+'.jsonl.gz');savegz(path,batch);paths.append(path.as_posix());batch.clear();dump(out/'progress.json',dict(processed=n,counts=dict(counts),negative_proofs=proofs,seconds=time.monotonic()-start));print(dict(processed=n,counts=dict(counts)),flush=True)
for c,old in zip(records(['results/E618/v1/cases.jsonl.gz']),records(load('results/E627/v1/summary.json')['decision_batches'])):
    if time.monotonic()-start>=p['max_seconds'] or Path(p['stop_marker']).exists():break
    assert c['case_id']==old['case_id'];r=decide_tables(**c['spec'],max_nodes=p['max_nodes'],max_states=p['max_states'],max_seconds=p['question_seconds'])
    for field in ['status','witness','negative_certificate','nodes','states','original_domain','stop_reason']:assert r[field]==old['result'][field],(c['case_id'],field)
    if r['status']=='IMPOSSIBLE':assert r['refutation'] is not None;proofs+=1;proofnodes+=len(r['refutation'].get('nodes',[]))
    else:assert r['refutation'] is None
    batch.append(dict(case_id=c['case_id'],result=r));counts[r['status']]+=1;n+=1
    if len(batch)>=1000:flush()
flush();assert sum(q.stat().st_size for q in out.rglob('*') if q.is_file())<p['max_artifact_bytes'];dump(out/'summary.json',dict(status='COMPLETE_EXECUTION' if n==p['questions'] else 'CENSORED',processed=n,counts=dict(counts),decision_batches=paths,fixtures=tr.testsRun,negative_proofs=proofs,refutation_nodes=proofnodes,all_original_trajectory_fields_identical=True,no_real_tables=True,seconds=time.monotonic()-start))
