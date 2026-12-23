from pathlib import Path
import sys,time,gzip,json,collections,unittest,io
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E642_completed_walk import limits,compare_completed
from src.statistics.sparse_expansion_refutation_tables import decide_sparse_tables

def inputs(kind,p):
    if kind=='QUAL':
        for path in load('results/E637/v1/summary.json')['batches']:
            with gzip.open(path,'rt',encoding='utf8') as f:
                for line in f:
                    c=json.loads(line)
                    for K in ['0','1']:
                        old=c['results_by_K'][K]
                        if old['status']=='IMPOSSIBLE':yield dict(original_case_id=c['case_id'],K=int(K),old_result_ref=path,table_spec=c['table_spec'],old=old)
    else:
        for target in p['native_targets']:
            with gzip.open(target['source_input_path'],'rt',encoding='utf8') as f:c=json.loads(f.readline());assert not f.readline()
            s=c['spec'];old=load(target['old_decision_path'])['results_by_K']['1'];assert c['case_id']==target['case_id'];yield dict(original_case_id=c['case_id'],K=1,old_result_ref=target['old_decision_path'],source_input_path=target['source_input_path'],table_spec=dict(unit_inventory=s['unit_inventory'],atom_alphabet=s['atom_alphabet'],groups=c['groups'],max_codeword_length=s['max_codeword_length']),old=old)

def run(kind):
    assert kind in ['QUAL','NATIVE'];p=load('data/metadata/E642_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E641_qualification_code_freeze.json')['bindings'])
    if kind=='NATIVE':
        check_guard('E642_INDEPENDENT_QUALIFICATION_CERTIFICATE_AUDIT');verify_bindings(load('data/metadata/E642_qualification_readiness_freeze.json')['bindings']);assert load('results/E642/v1/QUAL/independent_certificate_replay_audit.json')['all_complete']
    out=Path('results/E642/v1')/kind;out.mkdir(parents=True,exist_ok=False);(out/'batches').mkdir();start=time.monotonic();code=load('data/metadata/E641_qualification_code_freeze.json');stream=io.StringIO();tr=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromNames(code['test_modules']+['tests.test_E642_completed_walk']));(out/'fixtures.txt').write_text(stream.getvalue(),encoding='utf8');assert tr.wasSuccessful() and tr.testsRun==60;batch=[];paths=[];counts=collections.Counter();n=0;halt=None
    def flush():
        if not batch:return
        path=out/'batches'/('batch_'+str(len(paths)).zfill(4)+'.jsonl.gz');savegz(path,batch);paths.append(path.as_posix());batch.clear();dump(out/'progress.json',dict(processed=n,counts=dict(counts),seconds=time.monotonic()-start,halt=halt));print(dict(processed=n,counts=dict(counts)),flush=True)
    for c in inputs(kind,p):
        if time.monotonic()-start>=p['qualification_seconds' if kind=='QUAL' else 'native_seconds'] or Path(p['stop_marker']).exists():break
        old=c['old'];s=c['table_spec'];r=decide_sparse_tables(**s,max_expanded_units=c['K'],**limits(old));comparison=compare_completed(old,r) if r['status']=='IMPOSSIBLE' else dict(status='RESOURCE_CENSORED_NOT_A_CERTIFICATE' if r['status']=='UNKNOWN_CENSORED' else 'UNEXPECTED_ANSWER',old_nodes=old['nodes'],new_nodes=r['nodes'],old_states=old['states'],new_states=r['states']);record=dict(case_id=c['original_case_id']+'_K'+str(c['K']),original_case_id=c['original_case_id'],K=c['K'],old_result_ref=c['old_result_ref'],result=r,counter_comparison=comparison,resource_limits=limits(old),no_old_key_or_word_seed=True)
        if 'source_input_path' in c:record['source_input_path']=c['source_input_path']
        batch.append(record);n+=1;counts[r['status']]+=1
        if comparison['status'] in ['MISMATCH','UNEXPECTED_ANSWER'] or kind=='QUAL' and r['status']!='IMPOSSIBLE':halt='COUNTER_TRAJECTORY_OR_QUALIFICATION_FAILURE';dump(out/'failure.json',record)
        if kind=='NATIVE' or len(batch)>=250 or halt:flush()
        if sum(q.stat().st_size for q in out.rglob('*') if q.is_file())>=p['max_artifact_bytes']:halt='ARTIFACT_BUDGET'
        if halt:break
    flush();expected=p['qualification_questions' if kind=='QUAL' else 'native_questions'];dump(out/'summary.json',dict(status='CORRECTNESS_HALT' if halt=='COUNTER_TRAJECTORY_OR_QUALIFICATION_FAILURE' else 'COMPLETE_EXECUTION' if n==expected and halt is None else 'CENSORED',kind=kind,processed=n,expected=expected,counts=dict(counts),batches=paths,fixtures=60,halt=halt,seconds=time.monotonic()-start));assert halt!='COUNTER_TRAJECTORY_OR_QUALIFICATION_FAILURE'
