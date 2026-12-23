"""First frozen full-line process comparison, derived TRAIN only."""
import sys,time,json,gzip,hashlib,unittest
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1124_inputs import records,partition,GLYPHS,IDENTITY,load,gz,sha
from src.statistics.continuous_line import ContinuousLine,render
from src.statistics.count_free_gaps import score_state
from src.statistics.full_line_evaluation import line_score,summarize,decision

def write(p,x):
    with (R/p).open('x',encoding='utf-8') as f:json.dump(x,f,indent=2);f.write('\n')
def gzwrite(p,x):
    with (R/p).open('xb') as f:f.write(gzip.compress(json.dumps(x,separators=(',',':')).encode(),mtime=0))
def dimensions(s):return dict(events=s['total'],order0_rows=len(s['c0']),order1_rows=len(s['c1']),order2_rows=len(s['c2']),alphabet_events=len(s['alphabet']),roles=sorted({r['role'] for r in s['c0']}))
def main():
    start=time.monotonic();reg=load('data/metadata/E1124_preregistration.json');manifest=load('results/E1122/manifest.json')
    for packet in (reg,manifest,load('results/E1123/manifest.json'),load('data/metadata/E1122_code_freeze.json')):
        for p,h in packet['bindings'].items():assert sha(p)==h,p
    tests=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_continuous_line.py'));assert tests.wasSuccessful()
    paths=['src/statistics/continuous_line.py','src/statistics/full_line_evaluation.py','tools/E1124_inputs.py','tools/E1124_line_oracle.py',
        'tools/run_E1124.py','tools/audit_E1124.py','tests/test_continuous_line.py']
    write('data/metadata/E1124_code_freeze.json',dict(utc=datetime.now(timezone.utc).isoformat(),before_new_native_fit=True,tests=tests.testsRun,bindings={p:sha(p) for p in paths}))
    out=R/'results/E1124/v1';out.mkdir(parents=True,exist_ok=False);completed=0
    write('results/E1124/v1/started.json',dict(utc=datetime.now(timezone.utc).isoformat(),derived_TRAIN_only=True,executable=sys.executable,full_line_primary_no_oracle=True))
    def budget():
        assert time.monotonic()-start<reg['phase_seconds'],'900-second phase cap'
        assert sum(p.stat().st_size for p in out.rglob('*') if p.is_file())<reg['output_cap_bytes'],'128MiB output cap'
    try:
        summaries=[]
        for view in ('ZL_EVA','IT_EVA'):
            folder=f'results/E1124/v1/{view}';(R/folder).mkdir();allrows=records(view,manifest);rows=[];details=[]
            for fold in range(5):
                fit,target=partition(allrows,fold);model=ContinuousLine([render(r['stream'],r['cuts']) for r in fit],GLYPHS);snap=model.snapshot()
                resetpath=f'results/E1122/v1/{view}/model_fold{fold}.json';resetmodel=load(resetpath)
                # Counts/context dimensions of the original RESET prior are descriptive only.
                oldmodelpath=resetmodel['original_model_path'];assert sha(oldmodelpath)==resetmodel['original_model_sha256'];oldmodel=gz(oldmodelpath)
                assert oldmodel['fit_source_indices']==[r['source_index'] for r in fit] or set(oldmodel['fit_source_indices'])=={r['source_index'] for r in fit}
                raw=oldmodel['word']['prior']['lm']
                detail=dict(fold=fold,fit_source_indices=[r['source_index'] for r in fit],evaluation_source_indices=[r['source_index'] for r in target],
                    fit_groups=sorted({r['group'] for r in fit}),evaluation_groups=sorted({r['group'] for r in target}),
                    source_bindings={r[k]:sha(r[k]) for r in allrows for k in ('original_prediction_path','original_evaluation_path')},
                    model=snap,continuous_dimensions=dimensions(snap['lm']),reset_dimensions=dimensions(raw),
                    reset_model_path=resetpath,reset_model_sha256=sha(resetpath),reset_prior_path=oldmodelpath,reset_prior_sha256=sha(oldmodelpath))
                details.append({k:detail[k] for k in ('fold','continuous_dimensions','reset_dimensions')});modelpath=f'{folder}/model_fold{fold}.json.gz';gzwrite(modelpath,detail)
                (R/f'{folder}/fold{fold}').mkdir()
                for r in target:
                    identity={k:r[k] for k in IDENTITY};index=r['source_index'];p=model.predict_mask(r['stream']);pp=f'{folder}/fold{fold}/prediction_{index}.json.gz'
                    gzwrite(pp,dict(**identity,model_path=modelpath,model_sha256=sha(modelpath),stream=r['stream'],prediction=p,primary_prefix_law=True,secondary_given_glyphs=True,held_count_input=False))
                    observed=render(r['stream'],r['cuts']);continuous=score_state(p,r['cuts']);direct=model.log_probability(observed)
                    assert abs(direct-continuous['log_numerator'])<=1e-9
                    assert abs(r['reset']['log_numerator']-r['old_prediction']['log_partition']-r['reset']['log_probability'])<=1e-9
                    score=line_score(r['reset'],p,continuous);gzwrite(f'{folder}/fold{fold}/evaluation_{index}.json.gz',dict(**identity,
                        prediction_path=pp,prediction_sha256=sha(pp),original_prediction_path=r['original_prediction_path'],original_prediction_sha256=sha(r['original_prediction_path']),
                        original_evaluation_path=r['original_evaluation_path'],original_evaluation_sha256=sha(r['original_evaluation_path']),
                        cuts=r['cuts'],observed_spaced_line=observed,direct_continuous_full_log_probability=direct,score=score))
                    rows.append(dict(**identity,score=score));completed+=1
                    if completed%25==0:budget()
                write(f'{folder}/fold{fold}_complete.json',dict(lines=len(target),seconds=time.monotonic()-start));budget()
                print(view,fold,'full/glyph/mask scores saved',round(time.monotonic()-start,2),flush=True)
            summary=summarize(rows);summary.update(configuration=view,model_details=details,max_line_accounting_residual=max(abs(r['score']['accounting_residual']) for r in rows))
            write(f'{folder}/summary.json',summary);summaries.append(summary)
        outcome=decision(summaries);write('results/E1124/v1/summary.json',dict(outcome=outcome,configurations=summaries));budget()
        write('results/E1124/v1/complete.json',dict(complete=True,outcome=outcome,completed_lines=completed,seconds=time.monotonic()-start))
        write('results/E1124/production_output_freeze.json',dict(bindings={p.relative_to(R).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in out.rglob('*') if p.is_file()}))
        print('E1124 production',outcome,completed,round(time.monotonic()-start,2),flush=True)
    except BaseException as error:
        write('results/E1124/v1/FAILED.json',dict(type=type(error).__name__,message=str(error),completed_lines=completed,seconds=time.monotonic()-start,original_partial=True));raise
if __name__=='__main__':main()
