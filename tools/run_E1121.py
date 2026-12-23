"""First E1121 outcome: derived TRAIN masks only, fixed empirical ablation."""
import gzip,hashlib,json,sys,time,unittest
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from src.statistics.empirical_mask_ablation import LMOnlyMask,validate_original
from src.statistics.empirical_mask_evaluation import summarize
from src.statistics.boundary_masks_v2 import evaluate_mask
def load(p):return json.loads((R/p).read_text(encoding='utf-8-sig'))
def gz(p):return json.load(gzip.open(R/p,'rt',encoding='utf-8'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def write(p,x):
    with (R/p).open('x',encoding='utf-8') as f:json.dump(x,f,indent=2);f.write('\n')
def gzwrite(p,x):
    with (R/p).open('xb') as f:f.write(gzip.compress(json.dumps(x,separators=(',',':')).encode(),mtime=0))
def main():
    start=time.monotonic();reg=load('data/metadata/E1121_preregistration.json')
    for packet in (reg,load('results/E1120/manifest.json')):
        for p,h in packet['bindings'].items():assert sha(p)==h,p
    exposure=load('results/E1120/exposure.json');assert exposure['existing_TRAIN_only'] and exposure['no_VAL_FINAL_provider_TEST']
    tests=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_empirical_mask_ablation.py'));assert tests.wasSuccessful()
    code=['src/statistics/empirical_mask_ablation.py','src/statistics/empirical_mask_evaluation.py','tools/E1121_lm_oracle.py',
          'tests/test_empirical_mask_ablation.py','tools/run_E1121.py','tools/audit_E1121.py']
    write('data/metadata/E1121_code_freeze.json',dict(utc=datetime.now(timezone.utc).isoformat(),before_new_native_outcome=True,tests=tests.testsRun,bindings={p:sha(p) for p in code}))
    out=R/'results/E1121/v1';out.mkdir(parents=True,exist_ok=False);completed=0
    write('results/E1121/v1/started.json',dict(utc=datetime.now(timezone.utc).isoformat(),derived_TRAIN_only=True,new_raw_source_access=False,executable=sys.executable))
    def budget():
        assert time.monotonic()-start<reg['phase_seconds'],'900-second phase cap'
        assert sum(p.stat().st_size for p in out.rglob('*') if p.is_file())<reg['output_cap_bytes'],'128MiB new output cap'
    try:
        summaries=[]
        for view in ('ZL_EVA','IT_EVA'):
            folder=f'results/E1121/v1/{view}';(R/folder).mkdir();rows=[];meta=[];seen=set()
            for fold in range(5):
                oldmodelpath=f'results/E1120/v2/{view}/model_fold{fold}.json.gz';oldmodel=gz(oldmodelpath);model=LMOnlyMask(oldmodel['word'])
                detail=dict(fold=fold,original_model_path=oldmodelpath,original_model_sha256=sha(oldmodelpath),**model.snapshot());meta.append(detail)
                write(f'{folder}/model_fold{fold}.json',detail);(R/f'{folder}/fold{fold}').mkdir()
                for index in oldmodel['evaluation_source_indices']:
                    assert index not in seen;seen.add(index);oldpath=f'results/E1120/v2/{view}/fold{fold}/line_{index}.json.gz';old=gz(oldpath);validate_original(old,oldmodel,fold)
                    stream=tuple(old['stream']);cuts=tuple(old['cuts']);weights=model.weights(stream);ev=evaluate_mask(weights,cuts)
                    baselines={'GAP4':old['evaluation']['GAP4'],'MIX':old['evaluation']['WORD_QY']}
                    identity={k:old[k] for k in ('source_index','locus','page','group','fold','n_gaps','n_words')}
                    result=dict(**identity,original_path=oldpath,original_sha256=sha(oldpath),stream=stream,cuts=cuts,lm_segment_logs=weights,evaluation=dict(**baselines,LM=ev))
                    gzwrite(f'{folder}/fold{fold}/line_{index}.json.gz',result);rows.append(dict(**identity,evaluation=result['evaluation']));completed+=1
                    if completed%25==0:budget()
                write(f'{folder}/fold{fold}_complete.json',dict(seconds=time.monotonic()-start,lines=len(oldmodel['evaluation_source_indices'])));budget()
                print(view,fold,'complete',round(time.monotonic()-start,2),flush=True)
            summary=summarize(rows);oldsummary=load(f'results/E1120/v2/{view}/summary.json')
            assert summary['lines']==oldsummary['lines'] and summary['n_gaps']==oldsummary['n_gaps']
            for m,oldm in (('MIX','WORD_QY'),('GAP4','GAP4')):
                assert abs(summary['group_losses'][m]-oldsummary['group_losses'][oldm])<1e-12
                assert abs(summary['group_brier'][m]-oldsummary['group_brier'][oldm])<1e-12
            summary.update(configuration=view,model_details=meta,max_expected_cut_residual=max(r['evaluation']['LM']['expected_cut_residual'] for r in rows));write(f'{folder}/summary.json',summary);summaries.append(summary)
        outcome='LEXICAL_MASK_CONTRIBUTION_SUPPORTED' if all(s['primary'] and s['calibration'] for s in summaries) else 'LEXICAL_CONTRIBUTION_NOT_ESTABLISHED'
        write('results/E1121/v1/summary.json',dict(outcome=outcome,configurations=summaries));budget()
        write('results/E1121/v1/complete.json',dict(complete=True,outcome=outcome,seconds=time.monotonic()-start,completed_lines=completed))
        write('results/E1121/production_output_freeze.json',dict(bindings={p.relative_to(R).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in out.rglob('*') if p.is_file()}))
        print('E1121',outcome,completed,'lines',round(time.monotonic()-start,2),flush=True)
    except BaseException as error:
        write('results/E1121/v1/FAILED.json',dict(type=type(error).__name__,message=str(error),completed_lines=completed,seconds=time.monotonic()-start,original_partial=True));raise
if __name__=='__main__':main()
