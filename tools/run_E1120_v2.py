"""Frozen E1120 v2 TRAIN conditional boundary-mask production."""
import gzip,hashlib,json,sys,time,unittest,traceback
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from src.statistics.boundary_masks import WordMaskLaw,GraphicGaps,stream_cuts,gap_weights,prepare_lines
from src.statistics.boundary_masks_v2 import evaluate_mask
from src.statistics.boundary_mask_evaluation import summarize
ALPHABET=tuple('abcdefghijklmnopqrstuvxyz');VIEWS=('ZL','IT');NAMES=('GAP4','WORD_QY')
def load(p):return json.loads((R/p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def write(p,x):
    with (R/p).open('x',encoding='utf-8') as f:json.dump(x,f,indent=2);f.write('\n')
def gzwrite(p,x):
    with (R/p).open('xb') as f:f.write(gzip.compress(json.dumps(x,separators=(',',':')).encode(),mtime=0))
def main():
    start=time.monotonic();reg=load('data/metadata/E1120_preregistration.json')
    for p,h in reg['bindings'].items():assert sha(p)==h,p
    for packet in ('data/metadata/E1120_v1_pre_native_park.json','data/metadata/E1120_v2_preregistration.json'):
        for p,h in load(packet)['bindings'].items():assert sha(p)==h,p
    assert not (R/'results/E1120/v1').exists()
    assert not load('data/metadata/E1120_source_free_qualification.json')['feasible']
    qualification=load('data/metadata/E1120_v2_source_free_qualification.json');assert qualification['feasible'] and not qualification['native_data_read']
    tests=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_boundary_masks*.py'));assert tests.wasSuccessful()
    paths=['src/statistics/boundary_masks.py','src/statistics/boundary_mask_evaluation.py','tests/test_boundary_masks.py',
        'tools/E1120_mask_oracle.py','tools/qualify_E1120_v2.py','tools/run_E1120_v2.py','tools/audit_E1120_v2.py','data/metadata/E1120_v2_source_free_qualification.json']
    paths+=['src/statistics/boundary_masks_v2.py','tools/E1120_mask_oracle_v2.py','tests/test_boundary_masks_v2.py',
        'data/metadata/E1120_v1_pre_native_park.json','data/metadata/E1120_v2_preregistration.json',
        'experiments/E1120_V2_VECTOR_EXECUTION_ADDENDUM.md','tools/prepare_E1120_v2_runners.py']
    write('data/metadata/E1120_v2_code_freeze.json',dict(utc=datetime.now(timezone.utc).isoformat(),before_native_fit=True,tests=tests.testsRun,bindings={p:sha(p) for p in paths}))
    out=R/'results/E1120/v2';out.mkdir(parents=True,exist_ok=False)
    write('results/E1120/v2/started.json',dict(utc=datetime.now(timezone.utc).isoformat(),executable=sys.executable,TRAIN_only=True))
    completed=0
    try:
        def budget():
            assert time.monotonic()-start<reg['phase_seconds'],'900-second phase cap'
            assert sum(p.stat().st_size for p in out.rglob('*') if p.is_file())<reg['output_cap_bytes'],'256MiB output cap'
        split=load('data/metadata/folio_split.json');folds=load('data/metadata/E005_development_folds.json')['folds'];members=load('results/E030/v1/memberships.json');source=[]
        with gzip.open(R/'results/E030/v1/records.jsonl.gz','rt',encoding='utf-8') as f:
            for index,text in enumerate(f):
                r=json.loads(text);assert r['split']==split[r['folio_group']]['split']=='train' and r['page'] in split[r['folio_group']]['pages']
                if r['view'] in ('ZL|strict-v1','IT|strict-v1'):source.append((index,r))
        summaries=[]
        for view in VIEWS:
            folder=f'results/E1120/v2/{view}_EVA';(R/folder).mkdir()
            lines=prepare_lines(source,view+'|strict-v1',split,folds,members[view+'|strict-v1|native'],ALPHABET)
            scored=[];fitdetails=[]
            for fold in range(5):
                fitting=[line for line in lines if line['fold']!=fold];evaluation=[line for line in lines if line['fold']==fold]
                fg=sorted({line['group'] for line in fitting});eg=sorted({line['group'] for line in evaluation});assert not set(fg)&set(eg)
                word=WordMaskLaw([line['words'] for line in fitting],ALPHABET);gap=GraphicGaps([line['words'] for line in fitting])
                metadata=dict(fold=fold,fit_groups=fg,evaluation_groups=eg,fit_source_indices=[line['source_index'] for line in fitting],evaluation_source_indices=[line['source_index'] for line in evaluation])
                gzwrite(f'{folder}/model_fold{fold}.json.gz',dict(**metadata,word=word.snapshot(),gap=gap.snapshot()))
                fitdetail=dict(fold=fold,fit_lines=len(fitting),evaluation_lines=len(evaluation),fit_words=sum(len(l['words']) for l in fitting),
                    word_vocabulary=len(word.prior.words['ALL']),word_lm_order2_contexts=len(word.prior.lm.c2),gap_pair_contexts=len(gap.pairs),gap_four_contexts=len(gap.quads),
                    word_EOS_lower_bound=str(word.prior.lm.stopping_lower_bound()))
                (R/f'{folder}/fold{fold}').mkdir()
                for line in evaluation:
                    stream,cuts=stream_cuts(line['words']);ps=gap.probabilities(stream);wordlogs=word.weights(stream);graphic=gap_weights(ps)
                    evaluations={'GAP4':evaluate_mask(graphic,cuts),'WORD_QY':evaluate_mask(wordlogs,cuts)}
                    result=dict(**line,stream=stream,cuts=cuts,n_words=len(line['words']),n_gaps=len(stream)-1,gap_probabilities=ps,word_segment_logs=wordlogs,evaluation=evaluations)
                    gzwrite(f'{folder}/fold{fold}/line_{line["source_index"]}.json.gz',result)
                    scored.append(dict(**{k:v for k,v in line.items() if k!='words'},n_gaps=len(stream)-1,evaluation=evaluations));completed+=1
                    if completed%25==0:budget()
                fitdetails.append(fitdetail);write(f'{folder}/fold{fold}_complete.json',dict(fit_detail=fitdetail,seconds=time.monotonic()-start));budget()
                print(view,'fold',fold,'complete',round(time.monotonic()-start,2),flush=True)
            summary=summarize(scored);summary.update(configuration=view+'_EVA',fit_details=fitdetails,
                max_expected_cut_residual=max(r['evaluation'][m]['expected_cut_residual'] for r in scored for m in NAMES))
            write(f'{folder}/summary.json',summary);summaries.append(summary)
        outcome='MASK_WORD_LAW_SUPPORTED' if all(s['primary'] and s['calibration'] for s in summaries) else 'CRITERION_NOT_MET'
        write('results/E1120/v2/summary.json',dict(outcome=outcome,configurations=summaries));budget()
        write('results/E1120/v2/complete.json',dict(complete=True,outcome=outcome,seconds=time.monotonic()-start,completed_lines=completed))
        write('results/E1120/v2_production_output_freeze.json',dict(bindings={p.relative_to(R).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in out.rglob('*') if p.is_file()}))
        print('E1120 production',outcome,completed,'lines',round(time.monotonic()-start,2),flush=True)
    except BaseException as error:
        write('results/E1120/v2/FAILED.json',dict(type=type(error).__name__,message=str(error),completed_lines=completed,seconds=time.monotonic()-start,original_partial=True))
        raise
if __name__=='__main__':main()
