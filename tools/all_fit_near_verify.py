"""Independent aggregate reconstruction from new outputs, original sources0."""
import argparse,hashlib,json,os,subprocess,sys,time
from pathlib import Path
START=time.perf_counter();ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import all_fit_near_runner as io

def check_aggregates(data,grant):
    from tools import all_fit_near_study as study
    assert data['role']==io.scope.TAG and data['independent_confirmation'] is False
    assert data['query_spellings_in_output'] is False and data['global_parameters_unchanged_after_query']
    assert data['global_model_parameters_changed']==data['new_fit_parameters']==data['new_generations']==0
    assert set(data['group_roster'])==set(grant['groups'])
    totals={};panels={}
    for v in io.scope.VIEWS:
        reference=None
        for fold in range(5):
            key=v+'/fit'+str(fold);book=data['panels'][key];assert set(book)==set(grant['groups'])
            identities={}
            for g,r in book.items():
                assert set(r)=={'records','words','observed','expected','denominators','same_width_pairs'}
                assert r['records']>=0 and r['words']>=r['records'] and len(r['observed'])==len(r['denominators'])==4
                assert all(isinstance(z,int) and z>=0 for z in r['observed']+r['denominators'])
                assert r['denominators'][0]==r['denominators'][1] and r['denominators'][3]==r['words']
                assert r['observed'][0]<=r['same_width_pairs']<=r['denominators'][0]
                assert r['observed'][0]+r['observed'][1]<=r['denominators'][0]
                assert r['observed'][2]<=r['denominators'][2] and r['observed'][3]<=r['words']
                assert len(r['expected'])==4 and all(len(x)==4 and min(x)>=0 for x in r['expected'])
                identities[g]=[r['records'],r['words'],r['observed'][:3],r['denominators'],r['same_width_pairs']]
            if reference is None:reference=identities
            else:assert identities==reference,'Fit-dependent observed near/exact identities'
            panels[key]=book
        totals[v]=dict(records=sum(x[0] for x in reference.values()),words=sum(x[1] for x in reference.values()),
            observed_near_pairs=sum(x[2][0] for x in reference.values()),groups=len(reference))
        assert totals[v]['records']==data['query_coverage'][v]['records']==data['validation_projection'][v]['records']
        assert totals[v]['words']==data['query_coverage'][v]['words']==data['validation_projection'][v]['words']
        assert data['validation_projection'][v]['role']==io.scope.TAG
    rebuilt=study.assess(panels,grant,True)
    assert study.verdict(rebuilt)==data['outcome']
    assert all(x['stronger_lower_beyond_margin'] for x in rebuilt.values())==data['all_ten_stronger_lower_beyond_margin']
    return rebuilt,totals

def main():
    p=argparse.ArgumentParser();p.add_argument('--spec',required=True);a=p.parse_args();spec=io.load(a.spec)
    train,queries,out,directory=io.validate(spec,spec['owned']);pr=io.load(out+'/producer_complete.json');ar=io.load(out+'/auditor_complete.json')
    assert pr['status']=='COMPLETE' and ar['status']=='AUDIT_PASS' and pr['freeze_commit']==ar['freeze_commit']
    freeze=pr['freeze_commit'];assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    assert hashlib.sha256(subprocess.check_output(['git','show',freeze+':'+a.spec],cwd=ROOT)).hexdigest()==io.digest(a.spec)
    admitted=set();hashing=set();io.install_guard(a.spec,directory,admitted,hashing)
    io.write(out+'/verification_started.json',dict(pid=os.getpid(),freeze_commit=freeze,original_source_file_admissions=0));peak=0
    try:
        from tools import all_fit_near_study as study
        from tools.prepare_unit_edit_reference import working_set
        def budget():
            nonlocal peak
            peak=max(peak,working_set());assert peak<io.MEMORY_BYTES and time.perf_counter()-START<io.HARD_SECONDS
        for path,h in spec['bindings'].items():
            hashing.add(io.resolved(path))
            try:assert io.digest(path)==h,path
            finally:hashing.remove(io.resolved(path))
        for receipt in (pr,ar):
            assert len(receipt['outputs'])==2 and receipt['train_source_admissions']==receipt['query_source_admissions']==2
            assert receipt['all_models_sealed_before_any_query'] and receipt['global_parameters_unchanged_after_query']
            for path,h in receipt['outputs'].items():assert io.digest(path)==h,path
        values=[]
        with io.resolved(out+'/verification_metadata_journal.jsonl').open('xb') as journal:
            for path in io.metadata_paths(spec):
                journal.write(io.encode(dict(path=path,sha256=spec['bindings'][path],role='FROZEN_SCOPE_ROLE_METADATA')));journal.flush()
                admitted.add(io.resolved(path))
                try:values.append(io.load(path))
                finally:admitted.remove(io.resolved(path))
        grant=values[1] if spec['owned'] else values[2]
        if not spec['owned']:io.scope.authority(spec,grant);io.scope.authority(values[3],grant)
        canonical=[]
        for phase in ('producer','auditor'):
            seal=io.load(out+'/'+phase+'_train_seal.json')
            assert seal['freeze_commit']==freeze and seal['train_sources']==train and seal['sealed_before_any_query_read'] and seal['all_ten_fits']
            path=out+'/'+phase+'_train_models.json.gz';assert seal['models']=={path:io.digest(path)}
            canonical.append(io.read_archive(path,seal['models'][path]))
        assert io.compare(*canonical)[0]==0.
        assert canonical[0]['global_parameters_sealed_before_protected_read'] and canonical[0]['new_fit_parameters']==canonical[0]['new_rates']==0
        data=io.read_archive(out+'/producer.json.gz',pr['outputs'][out+'/producer.json.gz'])
        assert data['model_seal_sha256']==pr['outputs'][out+'/producer_train_models.json.gz']
        rebuilt,totals=check_aggregates(data,grant);maximum=io.compare(rebuilt,data['assessment']);budget()
        result=dict(status='PASS',outcome=data['outcome'],seconds=time.perf_counter()-START,peak_working_set_bytes=peak,
            original_source_file_admissions=0,protected_source_file_admissions=0,metadata_reads=io.metadata_paths(spec),maximum_delta=maximum,
            panels=10,unique_query_totals=totals,all_ten_canonical_models_identical_and_sealed=True,aggregate_moment_accounting_reconstructed=True,
            original_probability_integration_recomputed=False,shared_helpers='QUALIFIED_FIXED_GROUP_ESTIMATOR',new_generations=0)
        io.write(out+'/independent_verification.json',result);io.write(out+'/verification_finished.json',dict(status='PASS',pid=os.getpid()))
        print(json.dumps(result),flush=True)
    except BaseException as error:
        import traceback
        io.write(out+'/verification_original_failure.json',dict(status='FAILED',error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc(),
            original_source_file_admissions=0,protected_source_file_admissions=0,seconds=time.perf_counter()-START,peak_working_set_bytes=peak))
        raise
if __name__=='__main__':main()
