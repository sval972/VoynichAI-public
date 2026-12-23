"""Frozen matched-marginal projection and conserved native-mask scoring."""
import gzip,hashlib,json,sys,time,unittest
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from src.statistics.marginal_projection import project,score
from src.statistics.projection_evaluation import summarize
def load(p):return json.loads((R/p).read_text(encoding='utf-8-sig'))
def gz(p):return json.load(gzip.open(R/p,'rt',encoding='utf-8'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def write(p,x):
    with (R/p).open('x',encoding='utf-8') as f:json.dump(x,f,indent=2);f.write('\n')
def gzwrite(p,x):
    with (R/p).open('xb') as f:f.write(gzip.compress(json.dumps(x,separators=(',',':')).encode(),mtime=0))
def main():
    start=time.monotonic();reg=load('data/metadata/E1123_preregistration.json');oldmanifest=load('results/E1122/manifest.json');samekmanifest=load('results/E1121/manifest.json')
    for packet in (reg,oldmanifest,samekmanifest):
        for p,h in packet['bindings'].items():assert sha(p)==h,p
    tests=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_marginal_projection.py'));assert tests.wasSuccessful()
    paths=['src/statistics/marginal_projection.py','src/statistics/projection_evaluation.py','tests/test_marginal_projection.py',
        'tools/E1123_projection_oracle.py','tools/run_E1123.py','tools/audit_E1123.py']
    write('data/metadata/E1123_code_freeze.json',dict(utc=datetime.now(timezone.utc).isoformat(),before_native_projection_scores=True,tests=tests.testsRun,bindings={p:sha(p) for p in paths}))
    out=R/'results/E1123/v1';out.mkdir(parents=True,exist_ok=False);completed=0
    write('results/E1123/v1/started.json',dict(utc=datetime.now(timezone.utc).isoformat(),derived_TRAIN_only=True,new_fit=False,executable=sys.executable))
    def budget():
        assert time.monotonic()-start<reg['phase_seconds'],'900-second phase cap'
        assert sum(p.stat().st_size for p in out.rglob('*') if p.is_file())<reg['output_cap_bytes'],'128MiB output cap'
    try:
        summaries=[]
        for view in ('ZL_EVA','IT_EVA'):
            folder=f'results/E1123/v1/{view}';(R/folder).mkdir();rows=[];seen=set()
            for fold in range(5):
                (R/f'{folder}/fold{fold}').mkdir();prefix=f'results/E1122/v1/{view}/fold{fold}/prediction_'
                paths=sorted(p for p in oldmanifest['bindings'] if p.startswith(prefix) and p.endswith('.json.gz'))
                assert paths
                for oldpath in paths:
                    original=gz(oldpath);state=original['predictions']['STATE_FREE'];index=original['source_index']
                    assert index not in seen and original['fold']==fold and state['all_masks'] and not state['held_count_input'];seen.add(index)
                    identity={k:original[k] for k in ('source_index','locus','page','group','fold','n_gaps')}
                    projection=project(state);projectionpath=f'{folder}/fold{fold}/projection_{index}.json.gz'
                    gzwrite(projectionpath,dict(**identity,original_prediction_path=oldpath,original_prediction_sha256=sha(oldpath),projection=projection))
                    # Actual mask/count are read only after the full projected law is saved.
                    evalpath=oldpath.replace('/prediction_','/evaluation_');evaluation=gz(evalpath)
                    assert evaluation['prediction_path']==oldpath and evaluation['prediction_sha256']==sha(oldpath)
                    for k,v in identity.items():assert evaluation[k]==v
                    priorpath=evaluation['original_path'];assert samekmanifest['bindings'][priorpath]==evaluation['original_sha256'];prior=gz(priorpath)
                    cuts=tuple(evaluation['cuts']);assert prior['cuts']==list(cuts) and prior['group']==identity['group'] and prior['fold']==fold
                    basestate=evaluation['evaluation']['STATE_FREE'];conditional=prior['evaluation']['LM']
                    value=score(projection,cuts,basestate['log_probability'],conditional['log_probability'],basestate['brier_sum'])
                    result=dict(**identity,projection_path=projectionpath,projection_sha256=sha(projectionpath),original_evaluation_path=evalpath,
                        original_evaluation_sha256=sha(evalpath),same_k_path=priorpath,same_k_sha256=sha(priorpath),cuts=cuts,score=value)
                    gzwrite(f'{folder}/fold{fold}/evaluation_{index}.json.gz',result);rows.append(dict(**identity,score=value));completed+=1
                    if completed%25==0:budget()
                write(f'{folder}/fold{fold}_complete.json',dict(lines=len(paths),seconds=time.monotonic()-start));budget()
                print(view,fold,'projection/decomposition complete',round(time.monotonic()-start,2),flush=True)
            summary=summarize(rows);summary.update(configuration=view,max_line_accounting_residual=max(abs(r['score']['accounting_residual']) for r in rows),
                max_marginal_brier_difference=max(abs(r['score']['marginal_brier_difference']) for r in rows))
            write(f'{folder}/summary.json',summary);summaries.append(summary)
        outcome='COUPLING_BEYOND_MARGINALS_AND_COUNT_SUPPORTED' if all(s['primary'] and s['placement_support'] for s in summaries) else 'CRITERION_NOT_MET'
        write('results/E1123/v1/summary.json',dict(outcome=outcome,configurations=summaries));budget()
        write('results/E1123/v1/complete.json',dict(complete=True,outcome=outcome,completed_lines=completed,seconds=time.monotonic()-start))
        write('results/E1123/production_output_freeze.json',dict(bindings={p.relative_to(R).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in out.rglob('*') if p.is_file()}))
        print('E1123 production',outcome,completed,round(time.monotonic()-start,2),flush=True)
    except BaseException as error:
        write('results/E1123/v1/FAILED.json',dict(type=type(error).__name__,message=str(error),completed_lines=completed,seconds=time.monotonic()-start,original_partial=True));raise
if __name__=='__main__':main()
