"""Frozen TRAIN-only IID2/CHAIN2 fits, complete-word predictions and generation."""
import gzip,hashlib,json,sys,time,random,unittest
from pathlib import Path
from collections import defaultdict
from datetime import datetime,timezone
from fractions import Fraction as F
from math import fsum,log
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.statistics.word_class_sequence import WordClassSequence,context_index
from src.statistics.productive_q_words import ProductiveQ,GenerationCensor
from src.statistics.productive_q_evaluation import generation_metrics
from src.statistics.word_class_evaluation import summarize

VIEWS=('ZL_EVA','ZL_STA','IT_EVA','IT_STA');MODELS=('IID2','CHAIN2')
def load(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def gz(p):return json.load(gzip.open(ROOT/p,'rt',encoding='utf-8'))
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def dump(p,x):
    with (ROOT/p).open('x',encoding='utf-8') as f:json.dump(x,f,indent=2);f.write('\n')
def gzwrite(p,x):
    with (ROOT/p).open('xb') as f:f.write(gzip.compress(json.dumps(x,separators=(',',':')).encode(),mtime=0))
def role(i,n):return 'SECOND' if i==1 else ('LAST' if i==n-1 else 'INTERIOR')
def rows_for(line):
    return [dict(**{k:v for k,v in line.items() if k!='words'},index=i,word=w,previous_end=line['words'][i-1][-1],role=role(i,len(line['words']))) for i,w in enumerate(line['words']) if i]
def sequence(line,ids,base,q,y):
    rs=rows_for(line);densities=[base.probabilities(r['word'],r['role'],r['previous_end'])['RAW_QY'] for r in rs]
    assert all(p>0 for p in densities)
    return dict(source_index=line['source_index'],locus=line['locus'],page=line['page'],group=line['group'],fold=line['fold'],
        word_ids=[ids.get(r['word'],-1) for r in rs],contexts=[context_index(r['role'],r['previous_end'],y) for r in rs],
        base=[float(p) for p in densities],base_exact=[str(p) for p in densities],q_flags=[r['word'][0]==q for r in rs])

def main():
    start=time.monotonic();reg=load('data/metadata/E1118_preregistration.json')
    for p,h in reg['bindings'].items():assert sha(p)==h,p
    tests=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_word_class_sequence.py'));assert tests.wasSuccessful()
    code=['src/statistics/word_class_sequence.py','src/statistics/word_class_evaluation.py','tests/test_word_class_sequence.py',
          'tools/run_E1118.py','tools/audit_E1118.py','tools/E1118_state_oracle.py']
    dump('data/metadata/E1118_code_freeze.json',dict(utc=datetime.now(timezone.utc).isoformat(),before_native_fit=True,source_free_tests=tests.testsRun,bindings={p:sha(p) for p in code}))
    out=ROOT/'results/E1118/v1';out.mkdir(parents=True,exist_ok=False)
    dump('results/E1118/v1/started.json',dict(utc=datetime.now(timezone.utc).isoformat(),TRAIN_only=True,executable=sys.executable))
    def budget():
        assert time.monotonic()-start<reg['phase_seconds'],'900-second phase cap'
        assert sum(p.stat().st_size for p in out.rglob('*') if p.is_file())<reg['output_cap_bytes'],'256MiB output cap'
    split=load('data/metadata/folio_split.json');folds=load('data/metadata/E005_development_folds.json')['folds'];membership=load('results/E030/v1/memberships.json')
    source=[]
    with gzip.open(ROOT/'results/E030/v1/records.jsonl.gz','rt',encoding='utf-8') as f:
        for index,text in enumerate(f):
            r=json.loads(text);assert r['split']==split[r['folio_group']]['split']=='train' and r['page'] in split[r['folio_group']]['pages']
            if r['view'] in ('ZL|strict-v1','IT|strict-v1'):source.append((index,r))
    summaries=[];oldsummary=load('results/E1112/v1/summary.json')
    for v,config in enumerate(VIEWS):
        folder=out/config;folder.mkdir();witness,rep=config.split('_');q,y=('q','y') if rep=='EVA' else ('D1','A2')
        alphabet=tuple('abcdefghijklmnopqrstuvxyz') if rep=='EVA' else tuple(r['unit'] for r in load(f'results/E712/v1/{witness}_strict-v1_native_STA/analysis.json')['preferences'])
        selected=sorted([(i,r) for i,r in source if r['view']==witness+'|strict-v1'],key=lambda pair:pair[1]['locus_id'])
        assert [r['locus_id'] for _,r in selected]==sorted(membership[witness+'|strict-v1|native'])
        lines=[];native=defaultdict(list)
        for index,r in selected:
            words=[tuple(w) for w in r['tokens' if rep=='EVA' else 'units']]
            assert len(words)>=3 and all(w and set(w)<=set(alphabet) for w in words)
            line=dict(source_index=index,locus=r['locus_id'],page=r['page'],group=r['folio_group'],fold=folds[r['folio_group']],words=words);lines.append(line)
            native[line['group']].extend(words[1:])
        scored=[];generations={(m,r):[] for m in MODELS for r in range(2)};details=[]
        for fold in range(5):
            fitting=[l for l in lines if l['fold']!=fold];evaluation=[l for l in lines if l['fold']==fold]
            fitrows=[r for l in fitting for r in rows_for(l)];evalrows=[r for l in evaluation for r in rows_for(l)]
            baseline=ProductiveQ(fitrows,alphabet,q,y);old=gz(f'results/E1112/v1/{config}/model_fold{fold}.json.gz')
            assert {k:old[k] for k in baseline.snapshot()}==json.loads(json.dumps(baseline.snapshot()))
            assert sorted({l['group'] for l in fitting})==old['fit_groups'] and sorted({l['group'] for l in evaluation})==old['evaluation_groups']
            vocabulary=sorted({r['word'] for r in fitrows});ids={w:i for i,w in enumerate(vocabulary)}
            fitseq=[sequence(l,ids,baseline,q,y) for l in fitting];evalseq=[sequence(l,ids,baseline,q,y) for l in evaluation]
            oldpred=gz(f'results/E1112/v1/{config}/predictions_fold{fold}.json.gz')
            assert len(oldpred)==len(evalrows)
            for r,o in zip(evalrows,oldpred):
                for k,val in r.items():assert o[k]==(list(val) if isinstance(val,tuple) else val),(k,r['locus'])
                assert baseline.probabilities(r['word'],r['role'],r['previous_end'])['RAW_QY']==F(o['p']['RAW_QY'])
            relative=folder.relative_to(ROOT).as_posix()
            gzwrite(f'{relative}/inputs_fold{fold}.json.gz',dict(vocabulary=vocabulary,fitting=fitseq,evaluation=evalseq,fit_groups=old['fit_groups'],evaluation_groups=old['evaluation_groups']))
            fitted={};fitdetail=dict(fold=fold,fit_targets=len(fitrows),eval_targets=len(evalrows),vocabulary=len(vocabulary),contexts=6,classes=2,models={})
            for mi,name in enumerate(MODELS):
                model=WordClassSequence(vocabulary,name);model.initialize(fitseq)
                gzwrite(f'{relative}/checkpoint_fold{fold}_{name}_00.json.gz',dict(step=0,parameters=model.snapshot()))
                losses=[];maxresid=0.
                for step in range(1,21):
                    diagnostic=model.step(fitseq);losses.append(diagnostic['before_update_nll']);maxresid=max(maxresid,diagnostic['max_expected_count_residual'])
                    gzwrite(f'{relative}/checkpoint_fold{fold}_{name}_{step:02d}.json.gz',dict(step=step,parameters=model.snapshot(),**diagnostic))
                    budget()
                final_nll=-fsum(log(p['p']) for s in fitseq for p in model.predict(s));losses.append(final_nll)
                fitdetail['models'][name]=dict(training_nll=losses,loss_changes=[b-a for a,b in zip(losses,losses[1:])],max_expected_count_residual=maxresid,
                    stored_positive_count_entries=sum(len(r['entries']) for r in model.snapshot()['counts']),transition_free_parameters=2 if name=='CHAIN2' else 1)
                fitted[name]=model
                print(config,fold,name,'fit complete',round(time.monotonic()-start,2),flush=True)
            predictions=[];offset=0
            for line,s in zip(evaluation,evalseq):
                ps={m:fitted[m].predict(s) for m in MODELS}
                for t,r in enumerate(rows_for(line)):
                    row=dict(**r,p=dict(BASE=s['base_exact'][t],**{m:ps[m][t]['p'] for m in MODELS}),states={m:{k:val for k,val in ps[m][t].items() if k!='p'} for m in MODELS})
                    predictions.append(row);scored.append(row);offset+=1
            assert offset==len(evalrows);gzwrite(f'{relative}/predictions_fold{fold}.json.gz',predictions)
            for mi,name in enumerate(MODELS):
                model=fitted[name]
                for repetition in range(2):
                    seed=1118000+1000000*v+100000*mi+100*fold+repetition;rng=random.Random(seed);records=[]
                    for line in evaluation:
                        state=0 if rng.random()<model.pi_start[0] else 1;previous=line['words'][0];words=[];states=[];censor=None
                        for i in range(1,len(line['words'])):
                            r=role(i,len(line['words']));c=context_index(r,previous[-1],y);states.append(state)
                            try:word=model.draw_word(state,c,rng,lambda rng,cap:baseline.sample('RAW_QY',rng,r,previous[-1],cap))
                            except GenerationCensor as error:
                                censor=dict(index=i,stage=error.stage,prefix=error.prefix,next_unit=error.next_unit,full_word=error.full_word,remaining_slots_in_line=len(line['words'])-i);break
                            words.append(word);previous=word
                            if i+1<len(line['words']):state=0 if rng.random()<model.transition[state,0] else 1
                        record=dict(**{k:val for k,val in line.items() if k!='words'},seed=seed,generated_words=words,states=states,censor=censor,
                            first_supplied_sha256=hashlib.sha256(json.dumps(line['words'][0],separators=(',',':')).encode()).hexdigest())
                        records.append(record);generations[name,repetition].append(dict(record,first_supplied=line['words'][0]))
                    gzwrite(f'{relative}/generation_fold{fold}_{name}_{repetition}.json.gz',records);budget()
            details.append(fitdetail);dump(f'{relative}/fold{fold}_complete.json',dict(fit_detail=fitdetail,seconds=time.monotonic()-start))
            print(config,'fold',fold,'prediction/generation complete',round(time.monotonic()-start,2),flush=True)
        summary=summarize(scored);gen={m:[generation_metrics(generations[m,r],q,y,native) for r in range(2)] for m in MODELS}
        old=next(s for s in oldsummary['configurations'] if s['configuration']==config)
        complete=all(s['complete'] for values in gen.values() for s in values)
        primary=all(summary['gains'][k]['equal_group']>.01 and summary['gains'][k]['low']>0 for k in ('chain_over_iid','chain_over_base'))
        boundary=complete and all(s['q_delta'] is not None and s['q_delta']>0 for s in gen['CHAIN2'])
        recurrence=complete and fsum(s['mean_absolute_reuse_error'] for s in gen['CHAIN2'])/2<=fsum(s['mean_absolute_reuse_error'] for s in old['generation']['RAW_QY'])/2+.02
        summary.update(configuration=config,fit_details=details,generation=gen,generation_complete=complete,primary=primary,q_generation_support=boundary,recurrence_support=recurrence,
            frozen_baseline_recurrence=fsum(s['mean_absolute_reuse_error'] for s in old['generation']['RAW_QY'])/2)
        dump(f'{relative}/summary.json',summary);summaries.append(summary)
    complete=all(s['generation_complete'] for s in summaries);joint=all(s['primary'] and s['q_generation_support'] and s['recurrence_support'] for s in summaries)
    outcome='GENERATION_UNASSESSABLE' if not complete else ('WORD_CLASS_SEQUENCE_SUPPORTED' if joint else 'CRITERION_NOT_MET')
    dump('results/E1118/v1/summary.json',dict(outcome=outcome,configurations=summaries));budget()
    dump('results/E1118/v1/complete.json',dict(complete=True,outcome=outcome,seconds=time.monotonic()-start))
    dump('results/E1118/production_output_freeze.json',dict(bindings={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in out.rglob('*') if p.is_file()}))
    print(outcome,round(time.monotonic()-start,2),flush=True)
if __name__=='__main__':main()
