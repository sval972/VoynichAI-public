"""Frozen full-line glyph/word budget comparison on derived TRAIN only."""
import sys,time,json,gzip,hashlib,unittest
from pathlib import Path
from math import log
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1124_inputs import records,partition,load,gz,sha,IDENTITY
from tools.E1128_inputs import verify,baseline
from src.statistics.latent_line_budgets import CountMarginals,fit_budget,assess
from src.statistics.budget_evaluation import summarize,decision
OUTPUT_BYTES=0
def save(p,data):
    global OUTPUT_BYTES
    with (R/p).open('xb') as f:f.write(data)
    if p.startswith('results/E1128/'):OUTPUT_BYTES+=len(data)
def write(p,x):save(p,(json.dumps(x,indent=2)+'\n').encode())
def gzwrite(p,x):save(p,gzip.compress(json.dumps(x,separators=(',',':')).encode(),mtime=0))
def main():
    start=time.monotonic();reg=load('data/metadata/E1128_preregistration.json');manifest=load('results/E1122/manifest.json')
    for packet in (reg,manifest,load('results/E1124/manifest.json'),load('results/E1125/manifest.json'),load('data/metadata/E1125_code_freeze.json')):verify(packet)
    tests=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_latent_line_budgets.py'));assert tests.wasSuccessful()
    paths=['src/statistics/latent_line_budgets.py','src/statistics/budget_evaluation.py','tools/E1128_count_oracle.py','tools/E1128_inputs.py',
        'tools/run_E1128.py','tools/audit_E1128.py','tests/test_latent_line_budgets.py']
    write('data/metadata/E1128_code_freeze.json',dict(utc=datetime.now(timezone.utc).isoformat(),before_new_budget_fits_and_native_count_marginals=True,tests=tests.testsRun,bindings={p:sha(p) for p in paths}))
    out=R/'results/E1128/v1';out.mkdir(parents=True,exist_ok=False);completed=0
    write('results/E1128/v1/started.json',dict(utc=datetime.now(timezone.utc).isoformat(),derived_TRAIN_only=True,new_budget_mean_fits=True,new_character_fit=False,executable=sys.executable))
    def budget():
        assert time.monotonic()-start<reg['phase_seconds'],'900-second production phase cap'
        assert OUTPUT_BYTES<reg['output_cap_bytes'],'32MiB output cap'
    try:
        summaries=[]
        for view in ('ZL_EVA','IT_EVA'):
            folder=f'results/E1128/v1/{view}';(R/folder).mkdir();allrows=records(view,manifest);rows=[];details=[]
            for fold in range(5):
                fit,target=partition(allrows,fold);cp=f'results/E1124/v1/{view}/model_fold{fold}.json.gz';old=gz(cp)
                assert old['fit_source_indices']==[r['source_index'] for r in fit] and old['evaluation_source_indices']==[r['source_index'] for r in target]
                np=f'results/E1125/v1/{view}/normalizer_fold{fold}.json.gz';norm=gz(np);assert norm['model_path']==cp and norm['model_sha256']==sha(cp)
                wf=fit_budget([len(r['cuts'])+1 for r in fit]);gf=fit_budget([len(r['stream']) for r in fit]);fitpath=f'{folder}/fit_fold{fold}.json'
                detail=dict(fold=fold,WORD=wf,GLYPH=gf,fit_source_indices=[r['source_index'] for r in fit],evaluation_source_indices=[r['source_index'] for r in target],
                    fit_groups=sorted({r['group'] for r in fit}),evaluation_groups=sorted({r['group'] for r in target}),source_manifest_sha256=sha('results/E1122/manifest.json'),
                    bindings={p:sha(p) for p in (cp,np)},before_target_scores=True)
                write(fitpath,detail);details.append(dict(fold=fold,WORD=wf,GLYPH=gf))
                # Largest requested amount controls evaluation-cache work only, not fitting or support.
                max_k=max(len(r['cuts'])+1 for r in target);max_l=max(len(r['stream']) for r in target);marginal=CountMarginals(old['model']['lm'])
                assert abs(marginal.event_mass-norm['CONTINUOUS']['probability'])<=1e-11
                word=marginal.word_logs(max_k);glyph=marginal.glyph_logs(max_l);eventlog=norm['CONTINUOUS']['log2_probability']*log(2);kernelpath=f'{folder}/kernel_fold{fold}.json.gz'
                gzwrite(kernelpath,dict(fold=fold,fit_path=fitpath,fit_sha256=sha(fitpath),max_k=max_k,max_l=max_l,old_event_log=eventlog,
                    kernel=marginal.snapshot(),word_count_logs=word,glyph_count_joint_E_logs=glyph,before_target_scores=True));budget()
                (R/f'{folder}/fold{fold}').mkdir()
                for r in target:
                    identity={key:r[key] for key in IDENTITY};k=len(r['cuts'])+1;l=len(r['stream']);original=baseline(view,fold,r)
                    value=assess(original['full'],eventlog,k,l,word[k],glyph[l],wf,gf);assert abs(value['losses_bits']['CONT']-original['eligible_bits'])<=1e-9
                    gzwrite(f'{folder}/fold{fold}/evaluation_{r["source_index"]}.json.gz',dict(**identity,k=k,l=l,bindings=original['bindings'],
                        fit_path=fitpath,fit_sha256=sha(fitpath),kernel_path=kernelpath,kernel_sha256=sha(kernelpath),score=value))
                    rows.append(dict(**identity,score=value));completed+=1
                    if completed%25==0:budget()
                write(f'{folder}/fold{fold}_complete.json',dict(lines=len(target),seconds=time.monotonic()-start));budget();print(view,fold,'proper full-line extent contrasts saved',round(time.monotonic()-start,2),flush=True)
            summary=summarize(rows);summary.update(configuration=view,model_details=details,max_line_accounting_residual=max(abs(r['score']['accounting_residual']) for r in rows),max_budget_ratio_residual=max(r['score']['budget_ratio_residual'] for r in rows))
            write(f'{folder}/summary.json',summary);summaries.append(summary)
        outcome=decision(summaries);write('results/E1128/v1/summary.json',dict(outcome=outcome,configurations=summaries));budget()
        write('results/E1128/v1/complete.json',dict(complete=True,outcome=outcome,completed_lines=completed,budget_mean_fits=20,seconds=time.monotonic()-start))
        write('results/E1128/production_output_freeze.json',dict(bindings={p.relative_to(R).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in out.rglob('*') if p.is_file()}));budget()
        print('E1128 production',outcome,completed,round(time.monotonic()-start,2),flush=True)
    except BaseException as error:
        write('results/E1128/v1/FAILED.json',dict(type=type(error).__name__,message=str(error),completed_lines=completed,seconds=time.monotonic()-start,original_partial=True));raise
if __name__=='__main__':main()
