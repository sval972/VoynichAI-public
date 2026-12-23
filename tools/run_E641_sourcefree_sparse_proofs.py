from pathlib import Path
import sys,time,gzip,json,collections,io,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.sparse_expansion_refutation_tables import decide_sparse_tables
from src.statistics.sparse_refutation_verifier import verify_sparse_negative
p=load('data/metadata/E641_preregistration.json');code=load('data/metadata/E641_qualification_code_freeze.json');verify_bindings(p['bindings']);verify_bindings(code['bindings']);out=Path('results/E641/v1/QUAL');out.mkdir(parents=True,exist_ok=False);(out/'batches').mkdir();start=time.monotonic();stream=io.StringIO();tr=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromNames(code['test_modules']));(out/'fixtures.txt').write_text(stream.getvalue(),encoding='utf8');assert tr.wasSuccessful() and tr.testsRun==code['fixtures'];batch=[];paths=[];counts=collections.Counter();questions=models=verified=0
def flush():
    if not batch:return
    path=out/'batches'/('batch_'+str(len(paths)).zfill(3)+'.jsonl.gz');savegz(path,batch);paths.append(path.as_posix());batch.clear();dump(out/'progress.json',dict(models=models,questions=questions,counts=dict(counts),negative_proofs_verified=verified,seconds=time.monotonic()-start));print(dict(models=models,questions=questions),flush=True)
halt=False
for path in load('results/E637/v1/summary.json')['batches']:
    with gzip.open(path,'rt',encoding='utf8') as f:
        for line in f:
            if time.monotonic()-start>=p['qualification_seconds'] or Path(p['stop_marker']).exists():halt=True;break
            c=json.loads(line);s=c['table_spec'];results={}
            for K in [0,1]:
                r=decide_sparse_tables(**s,max_expanded_units=K,max_seconds=p['seconds_per_question'],max_nodes=p['max_nodes'],max_states=p['max_states']);old=c['results_by_K'][str(K)]
                for field in ['status','witness','full_sparse_key','original_domain','nodes','states','max_expanded_units','parent_status']:assert r[field]==old[field],(c['case_id'],K,field)
                if r['status']=='IMPOSSIBLE':
                    v=verify_sparse_negative(**s,result=r,max_expanded_units=K,max_seconds=p['proof_verification_seconds']);assert v['status']=='VERIFIED',(c['case_id'],K,v);verified+=1
                else:assert r['status']=='POSSIBLE'
                results[str(K)]=r;counts[r['status']]+=1;questions+=1
            batch.append(dict(case_id=c['case_id'],results_by_K=results));models+=1
            if models%250==0:flush()
    if halt:break
flush();assert sum(q.stat().st_size for q in out.rglob('*') if q.is_file())<104857600;dump(out/'summary.json',dict(status='COMPLETE_EXECUTION' if questions==21392 else 'CENSORED',models=models,questions=questions,counts=dict(counts),negative_proofs_verified=verified,batches=paths,fixtures=tr.testsRun,original_trajectory_fields_identical=True,no_real_tables=True,seconds=time.monotonic()-start))
