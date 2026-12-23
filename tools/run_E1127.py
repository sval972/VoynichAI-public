"""First registered complete-line MIX memory contrast, no new fitting."""
import sys,time,json,gzip,hashlib,unittest
from pathlib import Path
from math import log,fsum
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1124_inputs import records,partition,load,gz,sha,IDENTITY
from tools.E1127_inputs import verify,line_inputs
from src.statistics.complete_word_memory import selected_logs,assess
from src.statistics.complete_word_evaluation import summarize,decision
OUTPUT_BYTES=0
def save_bytes(p,data):
    global OUTPUT_BYTES
    with (R/p).open('xb') as f:f.write(data)
    if p.startswith('results/E1127/'):OUTPUT_BYTES+=len(data)
def write(p,x):save_bytes(p,(json.dumps(x,indent=2)+'\n').encode())
def gzwrite(p,x):save_bytes(p,gzip.compress(json.dumps(x,separators=(',',':')).encode(),mtime=0))
def main():
    start=time.monotonic();reg=load('data/metadata/E1127_preregistration.json');manifest=load('results/E1122/manifest.json')
    for packet in (reg,manifest,load('results/E1120/manifest.json'),load('results/E1121/manifest.json'),load('results/E1124/manifest.json'),load('results/E1125/manifest.json')):verify(packet)
    tests=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_complete_word_memory.py'));assert tests.wasSuccessful()
    paths=['src/statistics/complete_word_memory.py','src/statistics/complete_word_evaluation.py','tools/E1127_inputs.py','tools/E1127_word_oracle.py',
        'tools/run_E1127.py','tools/audit_E1127.py','tests/test_complete_word_memory.py']
    write('data/metadata/E1127_code_freeze.json',dict(utc=datetime.now(timezone.utc).isoformat(),before_native_full_line_contrasts=True,tests=tests.testsRun,bindings={p:sha(p) for p in paths}))
    out=R/'results/E1127/v1';out.mkdir(parents=True,exist_ok=False);completed=0;nwords=0
    write('results/E1127/v1/started.json',dict(utc=datetime.now(timezone.utc).isoformat(),derived_TRAIN_only=True,new_fit=False,executable=sys.executable))
    def budget():
        assert time.monotonic()-start<reg['phase_seconds'],'900-second phase cap'
        assert OUTPUT_BYTES<reg['output_cap_bytes'],'32MiB output cap'
    try:
        summaries=[]
        for view in ('ZL_EVA','IT_EVA'):
            folder=f'results/E1127/v1/{view}';(R/folder).mkdir();allrows=records(view,manifest);rows=[];details=[]
            for fold in range(5):
                fit,target=partition(allrows,fold);mp=f'results/E1120/v2/{view}/model_fold{fold}.json.gz';model=gz(mp)
                assert set(model['fit_source_indices'])=={r['source_index'] for r in fit} and set(model['evaluation_source_indices'])=={r['source_index'] for r in target}
                rp=f'results/E1122/v1/{view}/model_fold{fold}.json';reset=load(rp);assert reset['original_model_path']==mp and reset['original_model_sha256']==sha(mp)
                np=f'results/E1125/v1/{view}/normalizer_fold{fold}.json.gz';norm=gz(np);assert norm['reset_model_path']==rp and norm['reset_model_sha256']==sha(rp)
                ns=dict(MIXRESET=norm['RESET']['log2_probability']*log(2),LMRESET=norm['RESET']['log2_probability']*log(2),CONT=norm['CONTINUOUS']['log2_probability']*log(2))
                lex=next(r for r in model['word']['prior']['words'] if r['role']=='ALL')['entries'];detail=dict(fold=fold,rho=reset['rho'],
                    vocabulary=len(lex),fit_words=sum(n for w,n in lex),word_order2_rows=len(model['word']['prior']['lm']['c2']),
                    normalizer_logs=ns,fit_source_indices=[r['source_index'] for r in fit],evaluation_source_indices=[r['source_index'] for r in target],bindings={p:sha(p) for p in (mp,rp,np)})
                details.append(detail);write(f'{folder}/model_fold{fold}.json',detail);(R/f'{folder}/fold{fold}').mkdir()
                for r in target:
                    identity={k:r[k] for k in IDENTITY};old=line_inputs(view,fold,r);ms=selected_logs(old['mix']['word_segment_logs'],r['cuts']);ls=selected_logs(old['lm']['lm_segment_logs'],r['cuts'])
                    assert abs(fsum(ms)-old['mix']['evaluation']['WORD_QY']['log_numerator'])<=1e-9 and abs(fsum(ls)-old['lm']['evaluation']['LM']['log_numerator'])<=1e-9
                    raw=dict(LMRESET=old['full']['score']['log_probabilities']['RESET']['full'],CONT=old['full']['score']['log_probabilities']['CONTINUOUS']['full'])
                    score=assess(ms,ls,reset['rho'],raw,ns)
                    assert abs(raw['LMRESET']-r['reset']['log_numerator'])<=1e-9
                    for m,om in (('LMRESET','RESET'),('CONT','CONTINUOUS')):assert abs(score['losses_bits'][m]-old['eligible']['score']['conditional_losses_bits'][om])<=1e-9
                    gzwrite(f'{folder}/fold{fold}/evaluation_{r["source_index"]}.json.gz',dict(**identity,bindings=old['bindings'],cuts=r['cuts'],
                        mix_word_logs=ms,lm_word_logs=ls,score=score));rows.append(dict(**identity,score=score));completed+=1;nwords+=len(ms)
                    if completed%25==0:budget()
                write(f'{folder}/fold{fold}_complete.json',dict(lines=len(target),seconds=time.monotonic()-start));budget();print(view,fold,'complete-line memory contrasts saved',round(time.monotonic()-start,2),flush=True)
            s=summarize(rows);s.update(configuration=view,model_details=details,max_line_accounting_residual=max(abs(r['score']['accounting_residual']) for r in rows),
                max_stopping_cancellation_residual=max(abs(r['score']['stopping_cancellation_residual']) for r in rows));write(f'{folder}/summary.json',s);summaries.append(s)
        outcome=decision(summaries);write('results/E1127/v1/summary.json',dict(outcome=outcome,configurations=summaries));budget()
        write('results/E1127/v1/complete.json',dict(complete=True,outcome=outcome,completed_lines=completed,word_density_pairs=nwords,seconds=time.monotonic()-start))
        write('results/E1127/production_output_freeze.json',dict(bindings={p.relative_to(R).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in out.rglob('*') if p.is_file()}));budget()
        print('E1127 production',outcome,completed,nwords,round(time.monotonic()-start,2),flush=True)
    except BaseException as error:
        write('results/E1127/v1/FAILED.json',dict(type=type(error).__name__,message=str(error),completed_lines=completed,word_density_pairs=nwords,seconds=time.monotonic()-start,original_partial=True));raise
if __name__=='__main__':main()
