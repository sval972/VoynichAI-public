"""Frozen new TRAIN-only event-first production dispatcher; no historical worker."""
import argparse,gzip,hashlib,json,os,re,subprocess,sys,time
from pathlib import Path
START=time.perf_counter();ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.profile_cell_runner import encode,resolved,digest,load,write,read_archive,compare,install_guard
SOURCES={'results/E2240/producer.json.gz':'85c2c750b9a4840dc8705e71e84705ef6e030ad9cf41c7d4680af1e561160958','results/E2240/producer_models.json.gz':'d0f4d353222719d9504b12f0ac8e01f11d239b6ec5b53ec25dc37be2085204b2'}
ROLE='DERIVED_TRAIN_POST_EVENT_IDENTITY'
HARD_SECONDS=6000;MEMORY_BYTES=768*1024**2;MAIN_BYTES=64*1024**2;SEAL_BYTES=32*1024**2;PACKAGE_BYTES=256*1024**2

def validate(spec,owned):
    assert spec['owned'] is owned and spec['status']==('OWNED_FROZEN' if owned else 'FROZEN_READY')
    sources=spec['sources'];order=spec['source_order'];out=spec['out'];directory=resolved(out)
    assert len(sources)==len(order)==2 and set(sources)==set(order) and len({resolved(p) for p in sources})==2
    assert not set(sources)&set(spec['bindings']) and spec['role']==ROLE
    if owned:
        root=resolved(spec['owned_root']);assert root.is_relative_to(ROOT/'results/preparation/20261122_post_event/owned')
        assert directory.is_relative_to(root) and directory!=root
        assert all(resolved(p).is_relative_to(root) and not resolved(p).is_relative_to(directory) for p in sources)
        assert not set(sources.values())&set(SOURCES.values())
        assert spec['layout'] in spec['bindings'] and resolved(spec['layout']).is_relative_to(root)
    else:
        assert re.fullmatch(r'E\d+',spec['id']) and sources==SOURCES and order==list(SOURCES)
        assert out=='results/'+spec['id'] or spec.get('pure_execution_correction') is True and out=='results/'+spec['id']+'/recovery1'
    return sources,order,out,directory

def metadata_paths(spec):return [spec['layout']] if spec['owned'] else ['data/metadata/folio_split.json','data/metadata/E005_development_folds.json']

def phase_permission(phase,previous_status,prior_failure):
    assert phase in ('producer','auditor') and not prior_failure,'Original failed phase/scope is closed'
    if phase=='auditor':assert previous_status=='COMPLETE'
    return True

def main():
    p=argparse.ArgumentParser();p.add_argument('phase',choices=('preflight','producer','auditor'));p.add_argument('--owned',action='store_true');p.add_argument('--spec',required=True);p.add_argument('--freeze-commit',required=True);a=p.parse_args()
    spec=load(a.spec);sources,order,out,directory=validate(spec,a.owned);admitted=set();hashing=set();install_guard(a.spec,directory,admitted,hashing)
    assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==a.freeze_commit
    assert hashlib.sha256(subprocess.check_output(['git','show',a.freeze_commit+':'+a.spec],cwd=ROOT)).hexdigest()==digest(a.spec)
    for path,h in spec['bindings'].items():
        hashing.add(resolved(path))
        try:assert digest(path)==h,path
        finally:hashing.remove(resolved(path))
    if a.phase=='preflight':print('PREFLIGHT_PASS',flush=True);return
    phase=a.phase;assert not resolved(out+'/'+phase+'_started.json').exists();write(out+'/'+phase+'_started.json',dict(pid=os.getpid(),started_unix=time.time(),freeze_commit=a.freeze_commit,owned=a.owned))
    peak=0;consumed=[];metadata=[];outputs={};seals=0
    try:
        from tools import post_event_study as study
        from tools.prepare_unit_edit_reference import working_set
        def budget():
            nonlocal peak
            peak=max(peak,working_set());assert peak<MEMORY_BYTES and time.perf_counter()-START<HARD_SECONDS,'phase time/memory bound'
        previous=load(out+'/producer_complete.json')['status'] if phase=='auditor' and resolved(out+'/producer_complete.json').exists() else None
        phase_permission(phase,previous,bool(list(directory.glob('*failure.json'))))
        with resolved(out+'/'+phase+'_source_journal.jsonl').open('xb') as journal,resolved(out+'/'+phase+'_progress.jsonl').open('xb') as progress:
            def mark(path,h,role):journal.write(encode(dict(path=path,sha256=h,role=role)));journal.flush()
            def checkpoint(row):
                progress.write(encode(row));progress.flush();assert progress.tell()<5*1024**2;budget()
                if row.get('stage')=='EARLY_COST_PROJECTION' and a.owned:
                    projection=time.perf_counter()-START+row['projected_remaining_seconds']
                    write(out+'/'+phase+'_early_cost_projection.json',dict(projected_total_seconds=projection,qualification_safety_multiplier=1.5,passes=1.5*projection<HARD_SECONDS,planning_screen_only=True,batch=row))
                    assert 1.5*projection<HARD_SECONDS,'COST_PARK_EARLY_OWNED_PROJECTION' 
            values=[]
            for path in metadata_paths(spec):
                mark(path,spec['bindings'][path],'FROZEN_LAYOUT_METADATA');admitted.add(resolved(path))
                try:values.append(load(path));metadata.append(path)
                finally:admitted.remove(resolved(path))
            shape=values[0] if a.owned else dict(split=values[0],folds=values[1]['folds'])
            params=[]
            for path in order:
                mark(path,sources[path],'OWNED_POST_EVENT_TRAIN' if a.owned else ROLE);consumed.append(path);admitted.add(resolved(path))
                try:params.append(read_archive(path,sources[path]))
                finally:admitted.remove(resolved(path))
                budget()
            def seal(value):
                nonlocal seals
                assert seals==0 and value['globals_sealed_before_any_query_forecast'] and value['post_event_weights_sealed_before_queries'];seals+=1
                assert len(encode(value))<SEAL_BYTES
                path=out+'/'+phase+'_models.json.gz';write(path,value,True);outputs[path]=digest(path)
                write(out+'/'+phase+'_model_seal.json',dict(freeze_commit=a.freeze_commit,models={path:outputs[path]},sealed_before_any_query_forecast=True,fixed_models=10))
                checkpoint(dict(stage='ALL_FIXED_AND_RESERVE_IDENTITY_MODELS_SEALED',fits=10,new_free_scalars=20))
            genpath=out+'/'+phase+'_generations.jsonl.gz';genbytes=0
            with resolved(genpath).open('xb') as genraw,gzip.GzipFile(filename='',fileobj=genraw,mode='wb',mtime=0) as genfile:
                def generated(row):
                    nonlocal genbytes
                    encoded=encode(row);genbytes+=len(encoded);assert genbytes<64*1024**2
                    genfile.write(encoded);return hashlib.sha256(encoded).hexdigest()
                data=study.evaluate(*params,shape['split'],shape['folds'],a.owned,phase=='auditor',budget,checkpoint,seal,generated)
            outputs[genpath]=digest(genpath)
            assert seals==1 and data['global_parameters_unchanged_after_query'] and len(encode(data))<MAIN_BYTES
            candidate=out+('/producer.json.gz' if phase=='producer' else '/auditor_candidate.json.gz');write(candidate,data,True);outputs[candidate]=digest(candidate)
            maximum=None
            if phase=='auditor':
                parent=load(out+'/producer_complete.json');assert parent['status']=='COMPLETE' and parent['freeze_commit']==a.freeze_commit
                maximum=compare(read_archive(out+'/producer.json.gz',parent['outputs'][out+'/producer.json.gz']),data)
                assert parent['outputs'][out+'/producer_generations.jsonl.gz']==outputs[genpath],'Generated texts differ across P/A'
                compare(read_archive(out+'/producer_models.json.gz',parent['outputs'][out+'/producer_models.json.gz']),read_archive(out+'/auditor_models.json.gz',outputs[out+'/auditor_models.json.gz']))
            budget();package=sum(p.stat().st_size for p in directory.rglob('*') if p.is_file());assert package<PACKAGE_BYTES
            result=dict(status='COMPLETE' if phase=='producer' else 'AUDIT_PASS',freeze_commit=a.freeze_commit,owned=a.owned,outcome=data['outcome'],outputs=outputs,seconds=time.perf_counter()-START,peak_working_set_bytes=peak,maximum_audit_delta=maximum,original_source_file_admissions=0 if a.owned else len(consumed),owned_source_file_admissions=len(consumed) if a.owned else 0,metadata_reads=metadata,fixed_models_sealed_before_queries=True,global_parameters_unchanged_after_query=True,new_generations=data['new_generation_words'],protected_source_admissions=0,package_bytes=package)
            write(out+'/'+phase+'_complete.json',result);print(json.dumps({k:v for k,v in result.items() if k!='outputs'}),flush=True)
    except BaseException as error:
        import traceback
        write(out+'/'+phase+'_original_failure.json',dict(status='FAILED',error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc(),consumed=consumed,models_sealed=seals,seconds=time.perf_counter()-START,peak_working_set_bytes=peak))
        raise
if __name__=='__main__':main()
