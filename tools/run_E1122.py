"""First count-free native mask predictions, targets scored after saved prediction."""
import gzip,hashlib,json,sys,time,unittest
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from src.statistics.count_free_gaps import CountFreeGraph,predict_gaps,score_state,score_gaps
from src.statistics.count_free_evaluation import summarize
from src.statistics.empirical_mask_ablation import validate_original
def load(p):return json.loads((R/p).read_text(encoding='utf-8-sig'))
def gz(p):return json.load(gzip.open(R/p,'rt',encoding='utf-8'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def write(p,x):
    with (R/p).open('x',encoding='utf-8') as f:json.dump(x,f,indent=2);f.write('\n')
def gzwrite(p,x):
    with (R/p).open('xb') as f:f.write(gzip.compress(json.dumps(x,separators=(',',':')).encode(),mtime=0))
def verify_inputs(reg):
    for packet in (reg,load('results/E1120/manifest.json'),load('results/E1121/manifest.json')):
        for p,h in packet['bindings'].items():assert sha(p)==h,p
    # Check old code dependencies without reopening their raw-data inputs.
    for path in ('data/metadata/E1120_preregistration.json','data/metadata/E1120_v2_code_freeze.json','data/metadata/E1121_preregistration.json','data/metadata/E1121_code_freeze.json'):
        for p,h in load(path)['bindings'].items():
            if p.endswith('.py') and p.startswith(('src/','tools/','tests/')):assert sha(p)==h,p
def main():
    start=time.monotonic();reg=load('data/metadata/E1122_preregistration.json');verify_inputs(reg)
    tests=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_count_free_gaps.py'));assert tests.wasSuccessful()
    paths=['src/statistics/count_free_gaps.py','src/statistics/count_free_evaluation.py','tools/E1122_gap_oracle.py',
        'tests/test_count_free_gaps.py','tools/run_E1122.py','tools/audit_E1122.py']
    write('data/metadata/E1122_code_freeze.json',dict(utc=datetime.now(timezone.utc).isoformat(),before_count_free_native_outcome=True,tests=tests.testsRun,bindings={p:sha(p) for p in paths}))
    out=R/'results/E1122/v1';out.mkdir(parents=True,exist_ok=False);completed=0
    write('results/E1122/v1/started.json',dict(utc=datetime.now(timezone.utc).isoformat(),derived_TRAIN_only=True,held_count_input=False,executable=sys.executable))
    def budget():
        assert time.monotonic()-start<reg['phase_seconds'],'900-second phase cap'
        assert sum(p.stat().st_size for p in out.rglob('*') if p.is_file())<reg['output_cap_bytes'],'128MiB new output cap'
    try:
        summaries=[]
        for view in ('ZL_EVA','IT_EVA'):
            folder=f'results/E1122/v1/{view}';(R/folder).mkdir();rows=[];details=[];seen=set()
            for fold in range(5):
                oldmodelpath=f'results/E1120/v2/{view}/model_fold{fold}.json.gz';oldmodel=gz(oldmodelpath);model=CountFreeGraph(oldmodel)
                detail=dict(fold=fold,original_model_path=oldmodelpath,original_model_sha256=sha(oldmodelpath),**model.snapshot());details.append(detail);write(f'{folder}/model_fold{fold}.json',detail)
                (R/f'{folder}/fold{fold}').mkdir()
                for index in oldmodel['evaluation_source_indices']:
                    assert index not in seen;seen.add(index);basepath=f'results/E1120/v2/{view}/fold{fold}/line_{index}.json.gz';old=gz(basepath);validate_original(old,oldmodel,fold)
                    priorpath=f'results/E1121/v1/{view}/fold{fold}/line_{index}.json.gz';prior=gz(priorpath)
                    assert prior['original_path']==basepath and prior['original_sha256']==sha(basepath)
                    assert prior['stream']==old['stream'] and prior['group']==old['group'] and prior['fold']==fold
                    stream=tuple(prior['stream'])
                    # Both prediction calls below receive no observed cuts/count.
                    predictions=dict(STATE_FREE=model.predict(stream),GAP4_FREE=predict_gaps(old['gap_probabilities']))
                    prediction_path=f'{folder}/fold{fold}/prediction_{index}.json.gz'
                    identity={k:prior[k] for k in ('source_index','locus','page','group','fold','n_gaps')}
                    gzwrite(prediction_path,dict(**identity,stream=stream,predictions=predictions,held_count_input=False))
                    # Freeze this line's predictions before target scoring.
                    cuts=tuple(prior['cuts']);assert list(cuts)==old['cuts'] and len(cuts)+1==old['n_words']
                    evaluation=dict(STATE_FREE=score_state(predictions['STATE_FREE'],cuts),GAP4_FREE=score_gaps(predictions['GAP4_FREE'],cuts))
                    result=dict(**identity,original_path=priorpath,original_sha256=sha(priorpath),original_base_path=basepath,original_base_sha256=sha(basepath),
                        prediction_path=prediction_path,prediction_sha256=sha(prediction_path),cuts=cuts,actual_words=len(cuts)+1,evaluation=evaluation)
                    gzwrite(f'{folder}/fold{fold}/evaluation_{index}.json.gz',result);rows.append(dict(**identity,evaluation=evaluation));completed+=1
                    if completed%25==0:budget()
                write(f'{folder}/fold{fold}_complete.json',dict(lines=len(oldmodel['evaluation_source_indices']),seconds=time.monotonic()-start));budget()
                print(view,fold,'count-free predictions/target scores complete',round(time.monotonic()-start,2),flush=True)
            summary=summarize(rows);summary.update(configuration=view,model_details=details);write(f'{folder}/summary.json',summary);summaries.append(summary)
        outcome='COUNT_FREE_STATE_SUPPORTED' if all(s['primary'] and s['marginal_calibration'] and s['count_calibration'] for s in summaries) else 'CRITERION_NOT_MET'
        write('results/E1122/v1/summary.json',dict(outcome=outcome,configurations=summaries));budget()
        write('results/E1122/v1/complete.json',dict(complete=True,outcome=outcome,completed_lines=completed,seconds=time.monotonic()-start))
        write('results/E1122/production_output_freeze.json',dict(bindings={p.relative_to(R).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in out.rglob('*') if p.is_file()}))
        print('E1122 production',outcome,completed,round(time.monotonic()-start,2),flush=True)
    except BaseException as error:
        write('results/E1122/v1/FAILED.json',dict(type=type(error).__name__,message=str(error),completed_lines=completed,seconds=time.monotonic()-start,original_partial=True));raise
if __name__=='__main__':main()
