"""Frozen E1112 TRAIN-only full-word scoring and conditional generation."""
import gzip,hashlib,json,sys,time,unittest,random
from pathlib import Path
from collections import defaultdict
from datetime import datetime,timezone

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics.productive_q_words import ProductiveQ,MODELS,GenerationCensor
from src.statistics.productive_q_evaluation import score_summary,generation_metrics

def load(path):return json.loads((ROOT/path).read_text(encoding='utf-8-sig'))
def sha(path):return hashlib.sha256((ROOT/path).read_bytes()).hexdigest()
def dump(path,data):(ROOT/path).write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')
def gzjson(path,data):(ROOT/path).write_bytes(gzip.compress((json.dumps(data,separators=(',',':'))+'\n').encode(),mtime=0))
def role(i,n):return 'SECOND' if i==1 else ('LAST' if i==n-1 else 'INTERIOR')

def main():
    start=time.monotonic();reg=load('data/metadata/E1112_preregistration.json')
    for path,h in reg['bindings'].items():assert sha(path)==h,path
    suite=unittest.defaultTestLoader.discover('tests',pattern='test_productive_q_*.py')
    tests=unittest.TextTestRunner(verbosity=2).run(suite);assert tests.wasSuccessful()
    codepaths=['src/statistics/productive_q_words.py','src/statistics/productive_q_evaluation.py',
               'tests/test_productive_q_words.py','tests/test_productive_q_evaluation.py','tools/run_E1112.py']
    assert not (ROOT/'data/metadata/E1112_code_freeze.json').exists()
    dump('data/metadata/E1112_code_freeze.json',dict(utc=datetime.now(timezone.utc).isoformat(),
        bindings={p:sha(p) for p in codepaths},tests=tests.testsRun,before_TRAIN_fitting=True))
    out=ROOT/'results/E1112/v1';out.mkdir(parents=True,exist_ok=False)
    dump('results/E1112/v1/started.json',dict(utc=datetime.now(timezone.utc).isoformat(),argv=sys.argv,
        executable=sys.executable,TRAIN_only=True,VAL_scope_remains_closed=True))
    splits=load('data/metadata/folio_split.json');folds=load('data/metadata/E005_development_folds.json')['folds']
    membership=load('results/E030/v1/memberships.json');source=[]
    with gzip.open(ROOT/'results/E030/v1/records.jsonl.gz','rt',encoding='utf-8') as handle:
        for source_index,line in enumerate(handle):
            r=json.loads(line)
            assert r['split']==splits[r['folio_group']]['split']=='train' and r['page'] in splits[r['folio_group']]['pages']
            if r['view'] in ('ZL|strict-v1','IT|strict-v1'):source.append((source_index,r))
    summaries=[]
    for k,config in enumerate(('ZL_EVA','ZL_STA','IT_EVA','IT_STA')):
        witness,rep=config.split('_');folder=out/config;folder.mkdir()
        alphabet=tuple('abcdefghijklmnopqrstuvxyz') if rep=='EVA' else tuple(r['unit'] for r in
            load('results/E712/v1/'+witness+'_strict-v1_native_STA/analysis.json')['preferences'])
        q,y=('q','y') if rep=='EVA' else ('D1','A2')
        selected=sorted([(index,r) for index,r in source if r['view']==witness+'|strict-v1'],key=lambda v:v[1]['locus_id'])
        assert [r['locus_id'] for _,r in selected]==sorted(membership[witness+'|strict-v1|native'])
        lines=[];events=[];native=defaultdict(list)
        for index,r in selected:
            words=[tuple(w) for w in (r['tokens'] if rep=='EVA' else r['units'])]
            assert len(words)>=3 and all(w and set(w)<=set(alphabet) for w in words)
            fold=folds[r['folio_group']]
            lines.append(dict(source_index=index,locus=r['locus_id'],page=r['page'],group=r['folio_group'],fold=fold,words=words))
            for i in range(1,len(words)):
                event=dict(source_index=index,locus=r['locus_id'],page=r['page'],group=r['folio_group'],fold=fold,
                    index=i,word=words[i],previous_end=words[i-1][-1],role=role(i,len(words)))
                events.append(event);native[event['group']].append(event['word'])
        scored=[];generated={(m,replicate):[] for m in MODELS for replicate in range(2)}
        fitdetails=[]
        for fold in range(5):
            fitting=[r for r in events if r['fold']!=fold];evaluation=[r for r in events if r['fold']==fold]
            assert not {r['group'] for r in fitting}&{r['group'] for r in evaluation}
            model=ProductiveQ(fitting,alphabet,q,y)
            gzjson((folder/f'model_fold{fold}.json.gz').relative_to(ROOT),dict(fold=fold,
                fit_groups=sorted({r['group'] for r in fitting}),evaluation_groups=sorted({r['group'] for r in evaluation}),
                n_fit=len(fitting),n_evaluation=len(evaluation),**model.snapshot()))
            fitdetails.append(dict(fold=fold,n_fit=len(fitting),n_eval=len(evaluation),
                raw_vocabulary=sum(len(c) for c in model.raw.words.values()),base_vocabulary=sum(len(c) for c in model.base.words.values()),
                raw_lm_order2_rows=len(model.raw.lm.c2),base_lm_order2_rows=len(model.base.lm.c2),
                roleq_rows=len(model.roleq),wordq_rows=len(model.wordq),localq_rows=len(model.localq),rawqy_rows=len(model.rawqy),
                unsupported_fitting_channel=len(fitting)-len(model.base_records),
                raw_EOS_lower_bound=str(model.raw.lm.stopping_lower_bound()),base_EOS_lower_bound=str(model.base.lm.stopping_lower_bound())))
            predictions=[]
            for r in evaluation:
                probabilities=model.probabilities(r['word'],r['role'],r['previous_end'])
                row=dict(**r,p={name:str(p) for name,p in probabilities.items()},
                         channel_supported=model.canonical(r['word']) is not None)
                scored.append(row);predictions.append(row)
            gzjson((folder/f'predictions_fold{fold}.json.gz').relative_to(ROOT),predictions)
            templates=[r for r in lines if r['fold']==fold]
            for model_index,name in enumerate(MODELS):
                for replicate in range(2):
                    seed=1112000+1000000*k+100000*model_index+100*fold+replicate
                    rng=random.Random(seed);records=[]
                    for template in templates:
                        previous=template['words'][0];words=[];censor=None
                        for i in range(1,len(template['words'])):
                            try:
                                word=model.sample(name,rng,role(i,len(template['words'])),previous[-1])
                            except GenerationCensor as error:
                                censor=dict(index=i,stage=error.stage,prefix=error.prefix,next_unit=error.next_unit,
                                    full_word=error.full_word,remaining_slots_in_line=len(template['words'])-i)
                                break
                            words.append(word);previous=word
                        record=dict(source_index=template['source_index'],locus=template['locus'],page=template['page'],
                            group=template['group'],fold=fold,seed=seed,generated_words=words,censor=censor,
                            first_supplied_sha256=hashlib.sha256(json.dumps(template['words'][0],separators=(',',':')).encode()).hexdigest())
                        records.append(record)
                        generated[name,replicate].append(dict(record,first_supplied=template['words'][0]))
                    gzjson((folder/f'generation_fold{fold}_{name}_{replicate}.json.gz').relative_to(ROOT),records)
            dump('results/E1112/v1/progress.json',dict(configuration=config,completed_fold=fold,seconds=time.monotonic()-start))
            print(config,'fold',fold,'scoring/generation complete',round(time.monotonic()-start,2),flush=True)
            assert time.monotonic()-start<reg['phase_seconds']
            assert sum(p.stat().st_size for p in out.rglob('*') if p.is_file())<reg['output_cap_bytes']
        summary=score_summary(scored)
        gen={name:[generation_metrics(generated[name,r],q,y,native) for r in range(2)] for name in MODELS}
        complete=all(m['complete'] for values in gen.values() for m in values)
        q_support=complete and all(gen['LOCAL_Q'][r]['q_delta'] is not None and gen['WORD_Q'][r]['q_delta'] is not None and
            gen['LOCAL_Q'][r]['q_delta']>0 and gen['LOCAL_Q'][r]['q_delta']>gen['WORD_Q'][r]['q_delta'] for r in range(2))
        reuse_support=complete and sum(m['mean_absolute_reuse_error'] for m in gen['LOCAL_Q'])/2 <= \
            sum(m['mean_absolute_reuse_error'] for m in gen['RAW_QY'])/2+.02
        primary=summary['gains']['local_over_rawqy']['equal_group']>.01 and summary['gains']['local_over_rawqy']['low']>0
        secondary=summary['gains']['local_over_word']['equal_group']>0
        summary.update(configuration=config,fit_details=fitdetails,generation=gen,
            primary=primary,secondary=secondary,generation_complete=complete,q_generation_support=q_support,
            recurrence_support=reuse_support,unsupported_channel_targets=sum(not r['channel_supported'] for r in scored))
        dump((folder/'summary.json').relative_to(ROOT),summary);summaries.append(summary)
    complete=all(s['generation_complete'] for s in summaries)
    joint=all(s['primary'] and s['secondary'] and s['q_generation_support'] and s['recurrence_support'] for s in summaries)
    outcome='GENERATION_UNASSESSABLE' if not complete else ('JOINT_SUPPORTED' if joint else 'JOINT_NOT_SUPPORTED')
    dump('results/E1112/v1/summary.json',dict(configurations=summaries,outcome=outcome))
    dump('results/E1112/v1/exposure.json',dict(utc=datetime.now(timezone.utc).isoformat(),existing_TRAIN_only=True,
        source_sha256=sha('results/E030/v1/records.jsonl.gz'),no_VAL_feature_design=True,no_protected_text_opened=True,
        representations_not_independent=True,unit_sequence_not_decoded_EVA_likelihood=True))
    dump('results/E1112/v1/complete.json',dict(complete=True,outcome=outcome,seconds=time.monotonic()-start,tests=tests.testsRun))
    # Bind complete production outputs before any independent audit.
    paths=[p for p in out.rglob('*') if p.is_file()]
    dump('results/E1112/production_output_freeze.json',dict(bindings={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}))
    print('E1112 production complete',outcome,flush=True)

if __name__=='__main__':main()
