"""New sealed TRAIN-to-reused-VAL dispatch under the exact standing grant."""
import argparse,gzip,hashlib,json,os,re,subprocess,sys,time
from pathlib import Path
START=time.perf_counter();ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.profile_cell_runner import encode,resolved,digest,load,write,read_archive,compare,install_guard
from tools import all_fit_near_scope as scope

TRAIN={'results/E2238/producer.json.gz':'3662922e9723f0c25b84cd0792fd8fe8c0700ef550797400e17a6459dbdcac06',
    'results/E2237/producer_models.json.gz':'37a6bebc55f5cd7244f33ece60f1d563c2f97b5e5349c783a7c1dc3da3b4dc8e'}
GRANT='data/metadata/standing_reused_EVA_VAL_authority_20261031.json'
HARD_SECONDS=1200;MEMORY_BYTES=768*1024**2;MAIN_BYTES=16*1024**2;SEAL_BYTES=32*1024**2;PACKAGE_BYTES=128*1024**2

class QueryGate:
    def __init__(self):self.seal_hash=None;self.used=set()
    def seal(self,value):
        assert self.seal_hash is None and re.fullmatch(r'[a-f0-9]{64}',value)
        self.seal_hash=value
    def admit(self,view):
        assert self.seal_hash is not None and view in scope.VIEWS and view not in self.used
        self.used.add(view)

def phase_permission(phase,previous_status,prior_failure):
    assert phase in ('producer','auditor') and not prior_failure,'Retired source passes cannot be retried'
    if phase=='auditor':assert previous_status=='COMPLETE','Producer completion required before auditor source intake'
    return True

def validate(spec,owned):
    assert spec['owned'] is owned and spec['status']==('OWNED_FROZEN' if owned else 'FROZEN_READY')
    train=spec['train_sources'];queries=spec['query_sources'];out=spec['out'];directory=resolved(out)
    assert len(train)==2 and set(queries)==set(scope.VIEWS) and len({x['path'] for x in queries.values()})==2
    assert len(spec['train_source_order'])==2 and len(set(spec['train_source_order']))==2 and set(spec['train_source_order'])==set(train)
    allsources=set(train)|{x['path'] for x in queries.values()};assert len(allsources)==4 and not allsources&set(spec['bindings'])
    assert len({resolved(p) for p in allsources})==4
    if owned:
        root=resolved(spec['owned_root']);assert root.is_relative_to(ROOT/'results/preparation/20261122_all_fit_near/owned')
        assert directory.is_relative_to(root) and directory!=root
        assert all(resolved(p).is_relative_to(root) and not resolved(p).is_relative_to(directory) for p in allsources)
        assert not (set(train.values())|{x['sha256'] for x in queries.values()})&(set(TRAIN.values())|set(scope.SOURCES.values()))
        assert spec['role']=='OWNED_INVENTED_TRANSPORT_NOT_PROTECTED'
        assert all(resolved(spec[k]).is_relative_to(root) and spec[k] in spec['bindings'] for k in ('layout','grant'))
    else:
        assert train==TRAIN and spec['train_source_order']==list(TRAIN) and {x['path']:x['sha256'] for x in queries.values()}==scope.SOURCES
        assert spec['grant']==GRANT and spec['role']==scope.TAG and spec['independent_confirmation'] is False
        assert re.fullmatch(r'E\d+',spec['id']) and out=='results/'+spec['id']
        assert spec['grant'] in spec['bindings'] and spec['authority_application'] in spec['bindings']
    return train,queries,out,directory

def metadata_paths(spec):
    return [spec['layout'],spec['grant']] if spec['owned'] else ['data/metadata/folio_split.json','data/metadata/E005_development_folds.json',GRANT,spec['authority_application']]

def protected_ever_opened(out):
    for phase in ('producer','auditor'):
        path=resolved(out+'/'+phase+'_source_journal.jsonl')
        if path.exists() and any(json.loads(s)['role']==scope.TAG for s in path.read_text().splitlines()):return True
    return False

def main():
    p=argparse.ArgumentParser();p.add_argument('phase',choices=('preflight','producer','auditor'));p.add_argument('--spec',required=True)
    p.add_argument('--freeze-commit',required=True);p.add_argument('--owned',action='store_true');a=p.parse_args()
    spec=load(a.spec);train,queries,out,directory=validate(spec,a.owned)
    admitted=set();hashing=set();install_guard(a.spec,directory,admitted,hashing)
    assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==a.freeze_commit
    assert hashlib.sha256(subprocess.check_output(['git','show',a.freeze_commit+':'+a.spec],cwd=ROOT)).hexdigest()==digest(a.spec)
    for path,h in spec['bindings'].items():
        hashing.add(resolved(path))
        try:assert digest(path)==h,path
        finally:hashing.remove(resolved(path))
    if a.phase=='preflight':print('PREFLIGHT_PASS',flush=True);return
    phase=a.phase;assert not resolved(out+'/'+phase+'_started.json').exists()
    write(out+'/'+phase+'_started.json',dict(pid=os.getpid(),freeze_commit=a.freeze_commit,owned=a.owned,started_unix=time.time()))
    peak=0;consumed=[];metadata=[];sealed=False;querycount=0
    try:
        from tools import all_fit_near_study as study
        from tools.prepare_unit_edit_reference import working_set
        def budget():
            nonlocal peak
            peak=max(peak,working_set());assert peak<MEMORY_BYTES and time.perf_counter()-START<HARD_SECONDS,'phase time/memory bound'
        parent_status=load(out+'/producer_complete.json')['status'] if phase=='auditor' and resolved(out+'/producer_complete.json').exists() else None
        phase_permission(phase,parent_status,bool(list(directory.glob('*failure.json'))))
        gate=QueryGate()
        with resolved(out+'/'+phase+'_source_journal.jsonl').open('xb') as journal,resolved(out+'/'+phase+'_progress.jsonl').open('xb') as progress:
            def mark(path,h,role):
                journal.write(encode(dict(path=path,sha256=h,role=role)));journal.flush()
            def checkpoint(row):
                progress.write(encode(row));progress.flush();assert progress.tell()<5*1024**2;budget()
            values=[]
            for path in metadata_paths(spec):
                mark(path,spec['bindings'][path],'FROZEN_SCOPE_ROLE_METADATA');admitted.add(resolved(path))
                try:values.append(load(path));metadata.append(path)
                finally:admitted.remove(resolved(path))
            if a.owned:shape,grant=values
            else:
                split,folds,grant,application=values;shape=dict(split=split,folds=folds['folds'])
                assert application['status']=='APPLIED_EXISTING_STANDING_HUMAN_AUTHORITY' and application['not_a_new_human_reply'] is True
                scope.authority(spec,grant);scope.authority(application,grant)
                assert application['question_item_id']==grant['question_item_id'] and application['standing_grant_sha256']==spec['bindings'][GRANT]
            params=[]
            for path in spec['train_source_order']:
                h=train[path]
                mark(path,h,'OWNED_TRAIN_DEFINITION' if a.owned else 'NEW_EMITTED_TRAIN_DEFINITION');consumed.append(path);admitted.add(resolved(path))
                try:params.append(read_archive(path,h))
                finally:admitted.remove(resolved(path))
                budget()
            fits,canonical,before=study.seal_models(*params,shape['split'],shape['folds'],grant,phase=='auditor',a.owned,budget)
            assert len(encode(canonical))<SEAL_BYTES
            sealpath=out+'/'+phase+'_train_models.json.gz';write(sealpath,canonical,True);sealsha=digest(sealpath)
            if phase=='auditor':
                original=load(out+'/producer_train_seal.json')
                assert original['freeze_commit']==a.freeze_commit and original['train_sources']==train and original['sealed_before_any_query_read']
                parent=out+'/producer_train_models.json.gz';assert original['models']=={parent:digest(parent)}
                assert compare(read_archive(parent,original['models'][parent]),canonical)[0]==0.
            beforehash=study.prefix.old.base.digest(before)
            write(out+'/'+phase+'_train_seal.json',dict(freeze_commit=a.freeze_commit,train_sources=train,models={sealpath:sealsha},
                global_parameter_fingerprint=beforehash,sealed_before_any_query_read=True,all_ten_fits=True))
            sealed=True;gate.seal(sealsha);checkpoint(dict(stage='ALL_TRAIN_MODELS_SEALED',fits=10,sha256=sealsha))
            records={};coverage={}
            for view in scope.VIEWS:
                assert sealed;gate.admit(view)
                info=queries[view];path=info['path'];h=info['sha256']
                mark(path,h,'OWNED_INVENTED_QUERY_NOT_PROTECTED' if a.owned else scope.TAG);consumed.append(path);querycount+=1
                admitted.add(resolved(path))
                try:
                    blob=resolved(path).read_bytes();assert len(blob)<=16*1024**2 and hashlib.sha256(blob).hexdigest()==h
                    raw=gzip.decompress(blob);assert len(raw)<=64*1024**2
                finally:admitted.remove(resolved(path))
                records[view],coverage[view]=scope.project_records(raw,grant,shape['split'],phase=='auditor');del raw,blob
                assert coverage[view]['groups']==sorted(grant['groups'])
                if not a.owned:
                    assert (coverage[view]['records'],coverage[view]['words'],coverage[view]['glyphs'])=={'ZL_EVA':(307,2022,10962),'IT_EVA':(702,5130,26562)}[view]
                checkpoint(dict(stage='SCOPED_QUERY_PROJECTION',view=view,records=coverage[view]['records'],words=coverage[view]['words'],role=scope.TAG));budget()
            data=study.project_queries(records,fits,grant,phase=='auditor',budget,checkpoint)
            assert study.prefix.old.base.digest(study.state_snapshot(fits))==beforehash
            data.update(validation_projection=coverage,model_seal_sha256=sealsha,global_parameters_unchanged_after_query=True)
            assert len(encode(data))<MAIN_BYTES
            candidate=out+('/producer.json.gz' if phase=='producer' else '/auditor_candidate.json.gz');write(candidate,data,True)
            maximum=None
            if phase=='auditor':
                parent=load(out+'/producer_complete.json');assert parent['status']=='COMPLETE' and parent['freeze_commit']==a.freeze_commit
                maximum=compare(read_archive(out+'/producer.json.gz',parent['outputs'][out+'/producer.json.gz']),data)
            budget();package=sum(p.stat().st_size for p in directory.rglob('*') if p.is_file());assert package<PACKAGE_BYTES
            result=dict(status='COMPLETE' if phase=='producer' else 'AUDIT_PASS',freeze_commit=a.freeze_commit,owned=a.owned,outcome=data['outcome'],
                outputs={candidate:digest(candidate),sealpath:sealsha},seconds=time.perf_counter()-START,peak_working_set_bytes=peak,maximum_audit_delta=maximum,
                train_source_admissions=2,query_source_admissions=querycount,protected_source_admissions=0 if a.owned else querycount,
                metadata_reads=metadata,all_models_sealed_before_any_query=True,global_parameters_unchanged_after_query=True,new_generation=False,package_bytes=package)
            write(out+'/'+phase+'_complete.json',result);print(json.dumps({k:v for k,v in result.items() if k!='outputs'}),flush=True)
    except BaseException as error:
        import traceback
        protected=not a.owned and protected_ever_opened(out)
        write(out+'/'+phase+'_original_failure.json',dict(status='FAILED',error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc(),
            consumed=consumed,train_sealed=sealed,query_source_admissions=querycount,protected_ever_admitted=protected,remaining_protected_passes_retired=protected,
            seconds=time.perf_counter()-START,peak_working_set_bytes=peak))
        raise
if __name__=='__main__':main()
