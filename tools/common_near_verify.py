"""Output-only reconstruction of common masks, totals, group inference and seals."""
import argparse,hashlib,json,os,subprocess,sys,time
from pathlib import Path
START=time.perf_counter();ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import common_near_runner as io

def observed_from_records(records,stock):
    from math import comb
    page=None;previous=[];observed=[0,0,0,0];denominators=[0,0,0,0];same=0
    for r in records:
        if r['page']!=page:previous=[];page=r['page']
        words=r['text'].split(' ');denominators[0]+=comb(len(words),2);denominators[1]+=comb(len(words),2)
        denominators[2]+=len(words)*len(previous);denominators[3]+=len(words)
        for i,w in enumerate(words):
            observed[3]+=int(w not in stock)
            observed[2]+=sum(w==p for p in previous)
            for p in words[:i]:
                if len(p)==len(w):
                    same+=1;distance=sum(a!=b for a,b in zip(p,w))
                    observed[0]+=int(distance==1);observed[1]+=int(distance==0)
        previous=words
    return observed,denominators,same

def check_aggregates(data,shape):
    from tools import common_near_study as study
    assert data['source_role']==io.ROLE and data['protected_access'] is False
    assert data['new_generations']==0 and data['phase_local_global_parameter_fingerprint_verified'] and data['global_parameters_unchanged_after_query']
    assert data['full_original_models_reconstructed_before_refitting'] and not data['query_word_score_ledger_emitted']
    matched,disposition=study.match_locations(data['original_frames'],shape['split'],shape['folds'],True)
    assert disposition==data['matching_disposition'] and {v:study.qualified.old.base.digest(rs) for v,rs in matched.items()}==data['matched_record_digests']
    groups=sorted({r['group'] for r in matched[study.VIEWS[0]]});assert groups==data['common_groups']
    assert set(data['common_labels'])==set(groups)
    for g,z in data['common_labels'].items():
        a,b=(data['source_labels'][v][g] for v in study.VIEWS)
        assert z==(a if a==b else None) and z in ('A','B',None)
    expectedkeys={f+'__'+o for f in study.VIEWS for o in study.VIEWS};assert set(data['panels'])==expectedkeys
    totals={}
    stocks={v:{f:frozenset(w for r in matched[v] if r['fold'] not in (f,(f+1)%5) for w in r['text'].split(' ')) for f in range(5)} for v in study.VIEWS}
    for obs in study.VIEWS:
        reference=None;records=matched[obs];totals[obs]=dict(records=len(records),words=sum(len(r['text'].split(' ')) for r in records),groups=len(groups))
        for fitview in study.VIEWS:
            book=data['panels'][fitview+'__'+obs];assert set(book)==set(groups)
            identities={}
            for g,r in book.items():
                assert set(r)=={'records','words','observed','expected','denominators','same_width_pairs'}
                selected=[x for x in records if x['group']==g]
                assert r['records']==len(selected) and r['words']==sum(len(x['text'].split(' ')) for x in selected)
                actual,denoms,same=observed_from_records(selected,stocks[fitview][shape['folds'][g]])
                assert actual==r['observed'] and denoms==r['denominators'] and same==r['same_width_pairs'],'Saved observed events do not match literal matched TRAIN records'
                assert len(r['observed'])==len(r['denominators'])==4 and all(isinstance(n,int) and n>=0 for n in r['observed']+r['denominators'])
                assert r['denominators'][0]==r['denominators'][1] and r['denominators'][3]==r['words']
                assert r['observed'][0]<=r['same_width_pairs']<=r['denominators'][0] and r['observed'][0]+r['observed'][1]<=r['denominators'][0]
                assert r['observed'][2]<=r['denominators'][2] and r['observed'][3]<=r['words']
                assert len(r['expected'])==4 and all(len(x)==4 and min(x)>=0 for x in r['expected'])
                identities[g]=[r['records'],r['words'],r['observed'][:3],r['denominators'],r['same_width_pairs']]
            if reference is None:reference=identities
            else:assert identities==reference,'Observed pair accounting depends on fitted reading'
    for f in range(5):
        pair=[data['fit_definitions'][v][str(f)] for v in study.VIEWS]
        for d in pair:
            assert d['status']=='FIT_READY' and all(x['passes'] for x in d['classes'].values()) and d['reserve']['passes']
            expected={name:sorted({r['group'] for r in matched[study.VIEWS[0]] if predicate(r['fold'])}) for name,predicate in [('fitting_groups',lambda x:x not in (f,(f+1)%5)),('reserve_groups',lambda x:x==(f+1)%5),('query_groups',lambda x:x==f)]}
            for name,gs in expected.items():assert d[name]==gs
            assert not set(d['query_groups'])&set(d['fitting_groups']) and not set(d['query_groups'])&set(d['reserve_groups'])
        for name in ('fitting_groups','reserve_groups','query_groups','mixture_prior_exact'):assert pair[0][name]==pair[1][name]
    rebuilt=study.assess(data['panels'],True);assert study.verdict(rebuilt)==data['outcome']
    assert all(x['stronger_lower_beyond_margin'] for x in rebuilt.values())==data['all_four_stronger_lower_beyond_margin']
    return rebuilt,totals

def main():
    p=argparse.ArgumentParser();p.add_argument('--spec',required=True);a=p.parse_args();spec=io.load(a.spec)
    sources,order,out,directory=io.validate(spec,spec['owned']);pr=io.load(out+'/producer_complete.json');ar=io.load(out+'/auditor_complete.json')
    assert pr['status']=='COMPLETE' and ar['status']=='AUDIT_PASS' and pr['freeze_commit']==ar['freeze_commit']
    freeze=pr['freeze_commit'];assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    assert hashlib.sha256(subprocess.check_output(['git','show',freeze+':'+a.spec],cwd=ROOT)).hexdigest()==io.digest(a.spec)
    admitted=set();hashing=set();io.install_guard(a.spec,directory,admitted,hashing)
    io.write(out+'/verification_started.json',dict(pid=os.getpid(),freeze_commit=freeze,original_source_file_admissions=0));peak=0
    try:
        from tools.prepare_unit_edit_reference import working_set
        def budget():
            nonlocal peak
            peak=max(peak,working_set());assert peak<io.MEMORY_BYTES and time.perf_counter()-START<io.HARD_SECONDS
        for path,h in spec['bindings'].items():
            hashing.add(io.resolved(path))
            try:assert io.digest(path)==h,path
            finally:hashing.remove(io.resolved(path))
        for receipt in (pr,ar):
            assert len(receipt['outputs'])==2 and receipt['common_fits_sealed_before_queries'] and receipt['global_parameters_unchanged_after_query']
            assert receipt['protected_source_admissions']==0
            for path,h in receipt['outputs'].items():assert io.digest(path)==h,path
        values=[]
        with io.resolved(out+'/verification_metadata_journal.jsonl').open('xb') as journal:
            for path in io.metadata_paths(spec):
                journal.write(io.encode(dict(path=path,sha256=spec['bindings'][path],role='FROZEN_LAYOUT_METADATA')));journal.flush();admitted.add(io.resolved(path))
                try:values.append(io.load(path))
                finally:admitted.remove(io.resolved(path))
        shape=values[0] if spec['owned'] else dict(split=values[0],folds=values[1]['folds'])
        models=[]
        for phase in ('producer','auditor'):
            seal=io.load(out+'/'+phase+'_model_seal.json');assert seal['freeze_commit']==freeze and seal['sealed_before_any_query_forecast'] and seal['common_fits']==10
            path=out+'/'+phase+'_models.json.gz';assert seal['models']=={path:io.digest(path)};models.append(io.read_archive(path,seal['models'][path]))
        modeldelta=io.compare(*models);assert all(x['globals_sealed_before_any_query_forecast'] and not x['protected_data_in_model_definitions'] for x in models)
        data=io.read_archive(out+'/producer.json.gz',pr['outputs'][out+'/producer.json.gz']);rebuilt,totals=check_aggregates(data,shape);delta=io.compare(rebuilt,data['assessment']);budget()
        result=dict(status='PASS',outcome=data['outcome'],seconds=time.perf_counter()-START,peak_working_set_bytes=peak,original_source_file_admissions=0,protected_source_admissions=0,metadata_reads=io.metadata_paths(spec),maximum_delta=delta,maximum_model_delta=modeldelta,panels=4,unique_matched_totals=totals,aggregate_inference_and_matching_reconstructed=True,literal_observed_events_reclassified_from_new_output_frames=True,original_probability_integration_recomputed=False,new_generations=0,shared_helpers='QUALIFIED_FIXED_GROUP_ESTIMATOR_AND_MATCHING_JOIN')
        io.write(out+'/independent_verification.json',result);io.write(out+'/verification_finished.json',dict(status='PASS',pid=os.getpid()));print(json.dumps(result),flush=True)
    except BaseException as error:
        import traceback
        io.write(out+'/verification_original_failure.json',dict(status='FAILED',error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc(),original_source_file_admissions=0,seconds=time.perf_counter()-START,peak_working_set_bytes=peak));raise
if __name__=='__main__':main()
