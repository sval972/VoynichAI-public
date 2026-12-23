"""Frozen-model common-eligibility full-line score diagnostic."""
import sys,time,json,gzip,hashlib,unittest
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1124_inputs import records,partition,IDENTITY,load,gz,sha
from src.statistics.eligible_line import selection,reset_selection,adjusted_score
from src.statistics.eligible_evaluation import summarize,decision
def write(p,x):
    with (R/p).open('x',encoding='utf-8') as f:json.dump(x,f,indent=2);f.write('\n')
def gzwrite(p,x):
    with (R/p).open('xb') as f:f.write(gzip.compress(json.dumps(x,separators=(',',':')).encode(),mtime=0))
def main():
    start=time.monotonic();reg=load('data/metadata/E1125_preregistration.json');manifest=load('results/E1122/manifest.json')
    for packet in (reg,manifest,load('results/E1124/manifest.json'),load('data/metadata/E1124_code_freeze.json')):
        for p,h in packet['bindings'].items():assert sha(p)==h,p
    tests=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_eligible_line.py'));assert tests.wasSuccessful()
    paths=['src/statistics/eligible_line.py','src/statistics/eligible_evaluation.py','tools/E1125_selection_oracle.py','tools/run_E1125.py','tools/audit_E1125.py','tests/test_eligible_line.py']
    write('data/metadata/E1125_code_freeze.json',dict(utc=datetime.now(timezone.utc).isoformat(),before_native_normalizers=True,tests=tests.testsRun,bindings={p:sha(p) for p in paths}))
    out=R/'results/E1125/v1';out.mkdir(parents=True,exist_ok=False);completed=0
    write('results/E1125/v1/started.json',dict(utc=datetime.now(timezone.utc).isoformat(),derived_TRAIN_only=True,new_fit=False,executable=sys.executable))
    def budget():
        assert time.monotonic()-start<reg['phase_seconds'],'900-second phase cap'
        assert sum(p.stat().st_size for p in out.rglob('*') if p.is_file())<reg['output_cap_bytes'],'32MiB output cap'
    try:
        summaries=[]
        for view in ('ZL_EVA','IT_EVA'):
            folder=f'results/E1125/v1/{view}';(R/folder).mkdir();allrows=records(view,manifest);rows=[]
            for fold in range(5):
                fit,target=partition(allrows,fold);mp=f'results/E1124/v1/{view}/model_fold{fold}.json.gz';model=gz(mp)
                assert model['fit_source_indices']==[r['source_index'] for r in fit] and model['evaluation_source_indices']==[r['source_index'] for r in target]
                rp=model['reset_model_path'];assert sha(rp)==model['reset_model_sha256'];resetmodel=load(rp)
                continuous=selection(model['model']['lm']);reset=reset_selection(resetmodel['rho']);normpath=f'{folder}/normalizer_fold{fold}.json.gz'
                gzwrite(normpath,dict(fold=fold,model_path=mp,model_sha256=sha(mp),reset_model_path=rp,reset_model_sha256=sha(rp),CONTINUOUS=continuous,RESET=reset,before_target_scores=True))
                (R/f'{folder}/fold{fold}').mkdir()
                for r in target:
                    index=r['source_index'];identity={k:r[k] for k in IDENTITY};oldpath=f'results/E1124/v1/{view}/fold{fold}/evaluation_{index}.json.gz';old=gz(oldpath)
                    assert all(old[k]==v for k,v in identity.items()) and old['cuts']==list(r['cuts'])
                    score=adjusted_score({m:old['score']['losses_bits'][m]['full'] for m in ('RESET','CONTINUOUS')},reset,continuous,len(r['cuts'])+1)
                    gzwrite(f'{folder}/fold{fold}/evaluation_{index}.json.gz',dict(**identity,original_path=oldpath,original_sha256=sha(oldpath),normalizer_path=normpath,
                        normalizer_sha256=sha(normpath),actual_words=len(r['cuts'])+1,score=score));rows.append(dict(**identity,score=score));completed+=1
                    if completed%25==0:budget()
                write(f'{folder}/fold{fold}_complete.json',dict(lines=len(target),seconds=time.monotonic()-start));budget();print(view,fold,'eligibility normalization/scores saved',round(time.monotonic()-start,2),flush=True)
            summary=summarize(rows);summary.update(configuration=view,max_line_accounting_residual=max(abs(r['score']['accounting_residual']) for r in rows));write(f'{folder}/summary.json',summary);summaries.append(summary)
        outcome=decision(summaries);write('results/E1125/v1/summary.json',dict(outcome=outcome,configurations=summaries));budget()
        write('results/E1125/v1/complete.json',dict(complete=True,outcome=outcome,completed_lines=completed,seconds=time.monotonic()-start))
        write('results/E1125/production_output_freeze.json',dict(bindings={p.relative_to(R).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in out.rglob('*') if p.is_file()}));print('E1125 production',outcome,completed,round(time.monotonic()-start,2),flush=True)
    except BaseException as error:
        write('results/E1125/v1/FAILED.json',dict(type=type(error).__name__,message=str(error),completed_lines=completed,seconds=time.monotonic()-start,original_partial=True));raise
if __name__=='__main__':main()
