"""Recount category/word ledgers and reconstruct inference from NEW outputs only."""
import argparse,hashlib,json,os,subprocess,sys,time
from math import comb,fsum,isfinite
from collections import Counter
from pathlib import Path
import numpy as np
START=time.perf_counter();ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import gate_oracle_runner as io
from tools.internal_template_pure_helpers import LiteralMemory

def observed_targets(records,stock):
    previous=[];page=None;out=[];denoms=[0,0,0,0];same=0
    for r in records:
        if r['page']!=page:memory=LiteralMemory();previous=[];page=r['page']
        words=r['text'].split(' ');prefix=[];widths=Counter(map(len,words))
        same+=sum(comb(n,2) for n in widths.values());denoms[0]+=comb(len(words),2);denoms[1]+=comb(len(words),2);denoms[2]+=len(words)*len(previous);denoms[3]+=len(words)
        for j,w in enumerate(words):
            unknown=int(w not in stock);category=2*unknown+int(w in memory.word_counts(len(w)))
            actual=[sum(len(d)==len(w) and sum(a!=b for a,b in zip(d,w))==1 for d in prefix),sum(d==w for d in prefix),sum(d==w for d in previous),unknown]
            bounds=[sum(len(d)==len(w) for d in prefix)]*2+[sum(len(d)==len(w) for d in previous),1]
            out.append([r['locus'],j,len(w),category,actual,bounds]);memory.observe(w,j+1<len(words));prefix.append(w)
        previous=words
    return out,denoms,same

def check_aggregates(data,packet,shape):
    from tools import gate_oracle_study as study
    assert data['source_role']==io.ROLE and data['protected_access'] is False and data['global_parameters_unchanged_after_query']
    assert data['global_model_parameters_changed']==data['new_generations']==0 and data['extra_target_information']==['FITTING_VOCABULARY_UNFAMILIAR','QUALIFIED_512_ADDRESS_RETURN']
    assert data['target_spelling_or_edges_given'] is False and data['all_categories_prepared_before_actual_category_selection'] and data['unfamiliar_target_bit_supplied_not_predictively_assessed']
    assert data['original_frames']==packet['original_full_TRAIN_frames'] and data['fit_definition_digest']==study.core.qualified.old.base.digest(packet['definitions'])
    matched,disposition=study.common.match_locations(data['original_frames'],shape['split'],shape['folds'],True)
    assert disposition==data['matching_disposition']==packet['matching_disposition']
    assert {v:study.core.qualified.old.base.digest(rs) for v,rs in matched.items()}==data['matched_record_digests']
    groups=sorted({r['group'] for r in matched[study.VIEWS[0]]});assert data['common_groups']==groups
    assert set(data['panels'])=={f+'__'+o for f in study.VIEWS for o in study.VIEWS};totals={};maximum=0.
    for fitview in study.VIEWS:
        for f in range(5):
            d=packet['definitions'][fitview][str(f)]
            for name,fs in [('fitting_groups',set(range(5))-{f,(f+1)%5}),('reserve_groups',{(f+1)%5}),('query_groups',{f})]:assert d[name]==sorted({r['group'] for r in matched[fitview] if r['fold'] in fs})
        for obsview in study.VIEWS:
            key=fitview+'__'+obsview;book=data['panels'][key];assert set(book)==set(groups)
            for g,r in book.items():
                records=[x for x in matched[obsview] if x['group']==g];stock=frozenset(packet['models'][fitview][str(shape['folds'][g])]['stock'])
                targets,denoms,same=observed_targets(records,stock);ledger=r['word_ledger']
                assert len(ledger)==len(targets)==r['words'] and len(records)==r['records'] and denoms==r['denominators'] and same==r['same_width_pairs']
                for w,t in zip(ledger,targets):
                    assert len(w)==8 and w[:5]==t[:5],'Observed target/category ledger mismatch'
                    ordinary=np.array(w[5]);oracle=np.array(w[6]);logmass=np.array(w[7])
                    assert ordinary.shape==oracle.shape==(4,4) and logmass.shape==(4,)
                    assert np.all(np.isfinite(ordinary)) and np.all(np.isfinite(oracle)) and np.all(np.isfinite(logmass)) and np.max(logmass)<1e-8
                    assert min(ordinary.ravel())>=0 and min(oracle.ravel())>=0
                    assert all(oracle[:,3]==w[3]//2) and np.max(ordinary[:,3])<=1+1e-8
                    for k,bound in enumerate(t[5]):assert max(ordinary[:,k])<=bound+1e-8 and max(oracle[:,k])<=bound+1e-8
                actual=[sum(w[4][k] for w in ledger) for k in range(4)]
                ordinary=[[fsum(w[5][m][k] for w in ledger) for k in range(4)] for m in range(4)]
                oracle=[[fsum(w[6][m][k] for w in ledger) for k in range(4)] for m in range(4)]
                assert actual==r['observed'] and [sum(w[3]==c for w in ledger) for c in range(4)]==r['category_counts']
                assert io.compare(ordinary,r['ordinary_expected'])[0]<1e-12 and io.compare(oracle,r['oracle_expected'])[0]<1e-12
                maximum=max(maximum,float(np.max(abs(np.array(ordinary)-np.array(r['source_ordinary_expected'])))))
            totals[obsview]=dict(records=len(matched[obsview]),words=sum(len(r['text'].split(' ')) for r in matched[obsview]),groups=len(groups))
    assert maximum<1e-8 and abs(maximum-data['ordinary_source_maximum_delta'])<1e-12
    assert 0<=data['maximum_category_normalization_error']<1e-8 and 0<=data['maximum_total_expectation_identity_error']<1e-8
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
            assert len(receipt['outputs'])==2 and receipt['fixed_models_sealed_before_queries'] and receipt['global_parameters_unchanged_after_query'] and receipt['protected_source_admissions']==0
            for path,h in receipt['outputs'].items():assert io.digest(path)==h,path
        values=[]
        with io.resolved(out+'/verification_metadata_journal.jsonl').open('xb') as journal:
            for path in io.metadata_paths(spec):
                journal.write(io.encode(dict(path=path,sha256=spec['bindings'][path],role='FROZEN_LAYOUT_METADATA')));journal.flush();admitted.add(io.resolved(path))
                try:values.append(io.load(path))
                finally:admitted.remove(io.resolved(path))
        shape=values[0] if spec['owned'] else dict(split=values[0],folds=values[1]['folds']);models=[]
        for phase in ('producer','auditor'):
            seal=io.load(out+'/'+phase+'_model_seal.json');assert seal['freeze_commit']==freeze and seal['sealed_before_any_query_forecast'] and seal['fixed_models']==10
            path=out+'/'+phase+'_models.json.gz';assert seal['models']=={path:io.digest(path)};models.append(io.read_archive(path,seal['models'][path]))
        modeldelta=io.compare(*models);assert modeldelta[0]==0. and all(x['globals_sealed_before_any_query_forecast'] and not x['protected_data_in_model_definitions'] for x in models)
        data=io.read_archive(out+'/producer.json.gz',pr['outputs'][out+'/producer.json.gz']);rebuilt,totals=check_aggregates(data,models[0],shape);delta=io.compare(rebuilt,data['assessment']);budget()
        result=dict(status='PASS',outcome=data['outcome'],seconds=time.perf_counter()-START,peak_working_set_bytes=peak,original_source_file_admissions=0,protected_source_admissions=0,metadata_reads=io.metadata_paths(spec),maximum_delta=delta,maximum_model_delta=modeldelta,panels=4,unique_matched_totals=totals,word_ledger_moments_and_group_inference_reconstructed=True,literal_observed_events_and_categories_reclassified=True,original_probability_integration_recomputed=False,wordwise_total_expectation_algebra_recomputed=False,wordwise_algebra_checked_by_producer_auditor=True,new_generations=0,shared_helpers='QUALIFIED_FIXED_GROUP_ESTIMATOR_AND_LITERAL_512_ADDRESS_MEMORY')
        io.write(out+'/independent_verification.json',result);io.write(out+'/verification_finished.json',dict(status='PASS',pid=os.getpid()));print(json.dumps(result),flush=True)
    except BaseException as error:
        import traceback
        io.write(out+'/verification_original_failure.json',dict(status='FAILED',error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc(),original_source_file_admissions=0,seconds=time.perf_counter()-START,peak_working_set_bytes=peak));raise
if __name__=='__main__':main()
