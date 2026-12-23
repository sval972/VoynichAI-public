"""New guarded count dispatcher; original generators and workers are never run."""
import argparse,gzip,hashlib,io,json,os,re,subprocess,sys,time
from pathlib import Path
START=time.perf_counter();ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.profile_cell_runner import encode,resolved,digest,load,write,read_archive,compare,install_guard
SOURCES={'results/E2241/producer.json.gz':'b9e086d4d83f83ad7f59f7778f49ae14a43ad547189e9181aaa43756ba380db2','results/E2241/producer_generations.jsonl.gz':'4359df413bb55d6e5df7e83f83fcd9e6886e0694e64bf6b986682c6a4579620f','results/preparation/20261119_unit_edit_reference/frozen_palette.json':'c0f81674bc1a4d569723243573a1837edb605ea744a2eeae0f113d68ec1db2dd'}
ROLE='DERIVED_TRAIN_PALETTE_RELATIVE_COUNTS';HARD_SECONDS=600;MEMORY_BYTES=768*1024**2;MAIN_BYTES=32*1024**2;GEN_BYTES=64*1024**2;DEF_BYTES=64*1024;PACKAGE_BYTES=256*1024**2

def validate(spec,owned):
    assert spec['owned'] is owned and spec['status']==('OWNED_FROZEN' if owned else 'FROZEN_READY') and spec['role']==ROLE
    sources=spec['sources'];order=spec['source_order'];out=spec['out'];directory=resolved(out)
    assert len(sources)==len(order)==3 and set(sources)==set(order) and len({resolved(p) for p in sources})==3 and not set(sources)&set(spec['bindings'])
    if owned:
        root=resolved(spec['owned_root']);assert root.is_relative_to(ROOT/'results/preparation/20261122_palette_near/owned') and directory.is_relative_to(root) and directory!=root
        assert all(resolved(p).is_relative_to(root) and not resolved(p).is_relative_to(directory) for p in sources)
        assert not set(sources[p] for p in order[:2])&set(list(SOURCES.values())[:2])
        assert sources[order[2]]==list(SOURCES.values())[2] and spec['layout'] in spec['bindings'] and resolved(spec['layout']).is_relative_to(root)
    else:assert re.fullmatch(r'E\d+',spec['id']) and sources==SOURCES and order==list(SOURCES) and (out=='results/'+spec['id'] or spec.get('pure_execution_correction') is True and out=='results/'+spec['id']+'/recovery1')
    return sources,order,out,directory

def metadata_paths(spec):return [spec['layout']] if spec['owned'] else ['data/metadata/folio_split.json','data/metadata/E005_development_folds.json']

def generation_rows(raw):
    assert len(raw)<GEN_BYTES;plain=gzip.decompress(raw);assert len(plain)<GEN_BYTES
    for line in io.BytesIO(plain):yield json.loads(line)

def phase_permission(phase,previous,failed):
    assert not failed,'Original failed scope closed'
    if phase=='auditor':assert previous=='COMPLETE'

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
    phase=a.phase;assert not resolved(out+'/'+phase+'_started.json').exists()
    previous=load(out+'/producer_complete.json')['status'] if phase=='auditor' and resolved(out+'/producer_complete.json').exists() else None
    phase_permission(phase,previous,bool(list(directory.glob('*failure.json'))));write(out+'/'+phase+'_started.json',dict(pid=os.getpid(),freeze_commit=a.freeze_commit,owned=a.owned,started_unix=time.time()))
    peak=0;consumed=[];metadata=[];outputs={}
    try:
        from tools import palette_near_study as study
        from tools.prepare_unit_edit_reference import working_set
        def budget():
            nonlocal peak
            peak=max(peak,working_set());assert peak<MEMORY_BYTES and time.perf_counter()-START<HARD_SECONDS,'phase time/memory bound'
        with resolved(out+'/'+phase+'_source_journal.jsonl').open('xb') as journal,resolved(out+'/'+phase+'_progress.jsonl').open('xb') as progress:
            def mark(path,h,role):journal.write(encode(dict(path=path,sha256=h,role=role)));journal.flush()
            def checkpoint(row):progress.write(encode(row));progress.flush();assert progress.tell()<5*1024**2;budget()
            values=[]
            for path in metadata_paths(spec):
                mark(path,spec['bindings'][path],'FROZEN_LAYOUT_METADATA');admitted.add(resolved(path))
                try:values.append(load(path));metadata.append(path)
                finally:admitted.remove(resolved(path))
            shape=values[0] if a.owned else dict(split=values[0],folds=values[1]['folds'])
            parameters=[]
            for index,path in enumerate(order):
                role=('OWNED_POST_EVENT_MAIN' if a.owned else 'NEW_E2241_TRAIN_MAIN') if index==0 else ('OWNED_POST_EVENT_GENERATION' if a.owned else 'NEW_E2241_GENERATION') if index==1 else 'REUSABLE_RULE_DEFINITIONS_NOT_CORPUS'
                mark(path,sources[path],role);consumed.append(path);admitted.add(resolved(path))
                try:
                    if index==0:parameters.append(read_archive(path,sources[path]))
                    else:
                        raw=resolved(path).read_bytes();assert hashlib.sha256(raw).hexdigest()==sources[path]
                        assert len(raw)<(GEN_BYTES if index==1 else DEF_BYTES)
                        copy=out+'/'+phase+('_generations.jsonl.gz' if index==1 else '_definitions.json')
                        with resolved(copy).open('xb') as f:f.write(raw)
                        outputs[copy]=digest(copy);parameters.append(raw if index==1 else json.loads(raw))
                finally:admitted.remove(resolved(path))
                budget()
            data=study.evaluate(parameters[0],parameters[2],generation_rows(parameters[1]),shape['split'],shape['folds'],a.owned,phase=='auditor',budget,checkpoint)
            assert data['new_generations']==data['new_model_fits']==0 and len(encode(data))<MAIN_BYTES
            candidate=out+('/producer.json.gz' if phase=='producer' else '/auditor_candidate.json.gz');write(candidate,data,True);outputs[candidate]=digest(candidate);maximum=None
            if phase=='auditor':
                parent=load(out+'/producer_complete.json');assert parent['status']=='COMPLETE' and parent['freeze_commit']==a.freeze_commit
                maximum=compare(read_archive(out+'/producer.json.gz',parent['outputs'][out+'/producer.json.gz']),data)
                for suffix in ('_generations.jsonl.gz','_definitions.json'):assert parent['outputs'][out+'/producer'+suffix]==outputs[out+'/auditor'+suffix]
            budget();package=sum(p.stat().st_size for p in directory.rglob('*') if p.is_file());assert package<PACKAGE_BYTES
            receipt=dict(status='COMPLETE' if phase=='producer' else 'AUDIT_PASS',freeze_commit=a.freeze_commit,owned=a.owned,outcome=data['outcome'],outputs=outputs,seconds=time.perf_counter()-START,peak_working_set_bytes=peak,original_source_file_admissions=0 if a.owned else len(consumed),owned_source_file_admissions=len(consumed) if a.owned else 0,manuscript_corpus_source_admissions=0 if a.owned else 2,reusable_real_reference_definition_admissions=1,metadata_reads=metadata,maximum_audit_delta=maximum,new_generations=0,new_model_fits=0,existing_generated_words_recounted=data['words_from_existing_GENERATION'],generated_record_rows=data['generation_record_rows'],source_GEN_and_definition_bytes_preserved=True,typed_counts_reproduced=True,old_retention_outcome_unchanged=data['source_old_retention_outcome_unchanged'],protected_source_admissions=0,package_bytes=package)
            write(out+'/'+phase+'_complete.json',receipt);print(json.dumps({k:v for k,v in receipt.items() if k!='outputs'}),flush=True)
    except BaseException as error:
        import traceback
        write(out+'/'+phase+'_original_failure.json',dict(status='FAILED',error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc(),consumed=consumed,seconds=time.perf_counter()-START,peak_working_set_bytes=peak));raise
if __name__=='__main__':main()
