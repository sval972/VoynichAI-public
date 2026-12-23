"""New source-guarded P/A dispatch for crossed-factor generation."""
import argparse,hashlib,json,os,re,subprocess,sys,time
from pathlib import Path
START=time.perf_counter();ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.profile_cell_runner import encode,resolved,digest,load,write,read_archive,compare,install_guard,layout_paths
NATIVE_SOURCES={
 'results/E2236/producer.json.gz':'05672dc36cab56b3ed54b880bc5932239ce1e3983aedf678d496ab7f27e0aa05',
 'results/E2236/producer_models.json.gz':'37a6bebc55f5cd7244f33ece60f1d563c2f97b5e5349c783a7c1dc3da3b4dc8e'}
HARD_SECONDS=12000;MEMORY_BYTES=768*1024**2;PAYLOAD_BYTES=64*1024**2;RAW_GENERATION_BYTES=128*1024**2;PACKAGE_BYTES=512*1024**2


class CostProjectionExceeded(RuntimeError):pass


def conservative_projection(setup_seconds,first_cohort_seconds):
    assert setup_seconds>=0 and first_cohort_seconds>0
    return 1.5*(setup_seconds+19*first_cohort_seconds+600)


def validate(spec,owned):
    assert spec['owned'] is owned and spec['status']==('OWNED_FROZEN' if owned else 'FROZEN_READY')
    sources=spec['sources'];order=spec['source_order'];out=spec['out'];directory=resolved(out)
    assert len(sources)==len(order)==2 and set(sources)==set(order) and len({resolved(p) for p in sources})==2
    assert not set(sources).intersection(spec['bindings'])
    if owned:
        root=resolved(spec['owned_root']);assert root.is_relative_to(ROOT/'results/preparation/20261121_profile_factor/owned')
        assert directory.is_relative_to(root) and directory!=root
        assert resolved(spec['layout']).is_relative_to(root) and spec['layout'] in spec['bindings']
        assert all(resolved(p).is_relative_to(root) and not resolved(p).is_relative_to(directory) for p in sources)
        assert not set(sources.values()).intersection(NATIVE_SOURCES.values())
        assert spec['source_role']=='OWNED_INVENTED_PROFILE_FACTOR_CROSSOVER'
        if spec.get('producer_partial_replay_manifest'):
            manifest=resolved(spec['producer_partial_replay_manifest'])
            assert manifest.is_relative_to(root) and spec['producer_partial_replay_manifest'] in spec['bindings']
            assert spec['producer_recovery_number']==1
    else:
        assert not spec.get('producer_partial_replay_manifest'),'Native partial replay is not authorized by this owned recovery'
        assert sources==NATIVE_SOURCES and re.fullmatch(r'E\d+',spec['id']) and out=='results/'+spec['id']
        assert spec['source_role']=='DERIVED_TRAIN_PROFILE_FACTOR_CROSSOVER'
    return sources,order,out,directory


def main():
    parser=argparse.ArgumentParser();parser.add_argument('phase',choices=('preflight','producer','auditor'));parser.add_argument('--spec',required=True)
    parser.add_argument('--freeze-commit',required=True);parser.add_argument('--owned',action='store_true');args=parser.parse_args()
    spec=load(args.spec);sources,order,out,directory=validate(spec,args.owned)
    admitted=set();hashing=set();install_guard(args.spec,directory,admitted,hashing)
    assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==args.freeze_commit
    assert hashlib.sha256(subprocess.check_output(['git','show',args.freeze_commit+':'+args.spec],cwd=ROOT)).hexdigest()==digest(args.spec)
    for path,h in spec['bindings'].items():
        hashing.add(resolved(path))
        try:assert digest(path)==h,path
        finally:hashing.remove(resolved(path))
    if args.phase=='preflight':print('PREFLIGHT_PASS',flush=True);return
    phase=args.phase;assert not resolved(out+'/'+phase+'_started.json').exists()
    write(out+'/'+phase+'_started.json',dict(pid=os.getpid(),started_unix=time.time(),freeze_commit=args.freeze_commit,owned=args.owned))
    peak=0;outputs={};consumed=[];metadata_reads=[];generation_bytes=0;cohorts=0;projected=None
    replay_manifest=None;replayed=set()
    try:
        from tools import profile_factor_study as study
        from tools.prepare_unit_edit_reference import working_set
        def budget():
            nonlocal peak
            peak=max(peak,working_set());assert peak<MEMORY_BYTES and time.perf_counter()-START<HARD_SECONDS,'phase time/memory bound'
        with resolved(out+'/'+phase+'_source_journal.jsonl').open('xb') as journal,resolved(out+'/'+phase+'_progress.jsonl').open('xb') as progress:
            layout=[]
            for path in layout_paths(spec):
                journal.write(encode(dict(path=path,sha256=spec['bindings'][path],role='FROZEN_LAYOUT_METADATA')));journal.flush()
                admitted.add(resolved(path))
                try:layout.append(load(path));metadata_reads.append(path)
                finally:admitted.remove(resolved(path))
            shape=layout[0] if args.owned else dict(split=layout[0],folds=layout[1]['folds'])
            if phase=='producer' and spec.get('producer_partial_replay_manifest'):
                path=spec['producer_partial_replay_manifest']
                journal.write(encode(dict(path=path,sha256=spec['bindings'][path],role='OWNED_PARTIAL_RECOVERY_MANIFEST')));journal.flush()
                admitted.add(resolved(path))
                try:replay_manifest=load(path)
                finally:admitted.remove(resolved(path))
                assert len(replay_manifest['original_generated_partials'])==3344
            parameters=[]
            for path in order:
                journal.write(encode(dict(path=path,sha256=sources[path],role=spec['source_role'])));journal.flush()
                admitted.add(resolved(path));consumed.append(path)
                try:parameters.append(read_archive(path,sources[path]))
                finally:admitted.remove(resolved(path))
                budget()
            def checkpoint(row):
                progress.write(encode(row));progress.flush();assert progress.tell()<5*1024**2;budget()
            def save(v,g,mode,di,texts):
                nonlocal generation_bytes,cohorts
                key='/'.join((v,g,mode,str(di)));path=out+'/generation/'+phase+'/'+key+'.json.gz'
                generation_bytes+=len(encode(texts));assert generation_bytes<RAW_GENERATION_BYTES
                write(path,texts,True);outputs[path]=digest(path);cohorts+=1
                if replay_manifest is not None:assert outputs[path]==replay_manifest['original_generated_partials'][key]['sha256'],'Original partial bytes changed'
                return dict(key=key,sha256=outputs[path])
            def replay(v,g,mode,di,seed,records):
                assert args.owned and phase=='producer' and replay_manifest is not None
                key='/'.join((v,g,mode,str(di)));entry=replay_manifest['original_generated_partials'][key]
                assert key not in replayed
                path=entry['path'];oldroot=resolved(replay_manifest['original_root'])/'study/generation/producer'
                assert resolved(path).is_relative_to(oldroot)
                journal.write(encode(dict(path=path,sha256=entry['sha256'],role='OWNED_ORIGINAL_PARTIAL_GENERATED_OUTPUT',key=key,seed=seed)));journal.flush()
                admitted.add(resolved(path))
                try:texts=read_archive(path,entry['sha256'])
                finally:admitted.remove(resolved(path))
                assert len(texts)==len(records) and all([len(w) for w in t.split(' ')]==[len(w) for w in r['text'].split(' ')] for t,r in zip(texts,records))
                replayed.add(key);budget();return texts
            def cohort_budget(first_seconds):
                nonlocal projected
                assert cohorts==176
                elapsed=time.perf_counter()-START;setup=max(0.,elapsed-first_seconds)
                if replay_manifest is None:projected=conservative_projection(setup,first_seconds)
                else:projected=replay_manifest['original_conservative_projection_seconds']+1.5*elapsed
                checkpoint(dict(stage='FIRST_FULL_COHORT_COST_GATE',setup_seconds=setup,first_cohort_seconds=first_seconds,
                    conservative_1_5_projected_total_seconds=projected,phase_cap_seconds=HARD_SECONDS,
                    cost_basis='ORIGINAL_FAILED_GENERATION_PLUS_RECOVERY_ELAPSED' if replay_manifest is not None else 'MEASURED_NEW_GENERATION'))
                if projected>HARD_SECONDS:raise CostProjectionExceeded('First complete cohort predicts '+str(projected)+' seconds > '+str(HARD_SECONDS))
            data=study.evaluate(*parameters,shape['split'],shape['folds'],phase=='auditor',args.owned,budget,checkpoint,save,cohort_budget,replay if replay_manifest is not None else None)
            if replay_manifest is not None:assert replayed==set(replay_manifest['original_generated_partials'])
            assert cohorts==3344 and len(encode(data))<PAYLOAD_BYTES
            candidate=out+('/producer.json.gz' if phase=='producer' else '/auditor_candidate.json.gz');write(candidate,data,True);outputs[candidate]=digest(candidate)
            modelpath=out+'/'+phase+'_models.json.gz';write(modelpath,parameters[1],True);outputs[modelpath]=digest(modelpath)
            maximum=None
            if phase=='auditor':
                previous=load(out+'/producer_complete.json');assert previous['status']=='COMPLETE' and previous['freeze_commit']==args.freeze_commit
                assert previous['cohorts']==cohorts and len(previous['outputs'])==3346
                for v,x in data['views'].items():
                    for g,r in x['book'].items():
                        for mode,rows in r['generation'].items():
                            for di,row in enumerate(rows):
                                parent=out+'/generation/producer/'+v+'/'+g+'/'+mode+'/'+str(di)+'.json.gz'
                                assert row['output']['sha256']==previous['outputs'][parent],'Generated text mismatch'
                maximum=compare(read_archive(out+'/producer.json.gz',previous['outputs'][out+'/producer.json.gz']),data)
                compare(read_archive(out+'/producer_models.json.gz',previous['outputs'][out+'/producer_models.json.gz']),parameters[1])
            budget();package=sum(p.stat().st_size for p in directory.rglob('*') if p.is_file());assert package<PACKAGE_BYTES
            receipt=dict(status='COMPLETE' if phase=='producer' else 'AUDIT_PASS',outcome=data['outcome'],owned=args.owned,outputs=outputs,
                seconds=time.perf_counter()-START,peak_working_set_bytes=peak,freeze_commit=args.freeze_commit,
                original_source_file_admissions=0 if args.owned else len(consumed),owned_source_file_admissions=len(consumed) if args.owned else 0,
                layout_metadata_reads=metadata_reads,maximum_audit_delta=maximum,original_parameters_changed=False,
                cohorts=cohorts,raw_generation_bytes=generation_bytes,package_bytes=package,
                early_conservative_cost_projection_seconds=projected,inherited_forecast_algebra_maximum_delta=data['inherited_forecast_algebra_maximum_delta'])
            receipt.update(producer_partial_replay=replay_manifest is not None,original_partial_cohort_reads=len(replayed),
                new_random_draw_cohorts=0 if replay_manifest is not None else cohorts,
                original_sampling_attempt_seconds=replay_manifest['original_sampling_attempt_seconds'] if replay_manifest is not None else 0.,
                cumulative_producer_attempt_seconds=(replay_manifest['original_sampling_attempt_seconds']+receipt['seconds']) if replay_manifest is not None else receipt['seconds'])
            write(out+'/'+phase+'_complete.json',receipt);print(json.dumps({k:v for k,v in receipt.items() if k!='outputs'}),flush=True)
    except BaseException as error:
        import traceback
        write(out+'/'+phase+'_original_failure.json',dict(status='COST_PARK' if isinstance(error,CostProjectionExceeded) else 'FAILED',
            error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc(),seconds=time.perf_counter()-START,
            peak_working_set_bytes=peak,consumed=consumed,cohorts=cohorts,raw_generation_bytes=generation_bytes,
            conservative_cost_projection_seconds=projected))
        raise
if __name__=='__main__':main()
