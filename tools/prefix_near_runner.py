"""New strictly frozen observed-prefix calibration dispatch; no old entrypoint."""
import argparse,hashlib,json,os,re,subprocess,sys,time
from pathlib import Path
START=time.perf_counter();ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.productive_profile_runner import encode,resolved,digest,load,write,read_archive,compare
NATIVE_SOURCES={
 'results/E2236/producer.json.gz':'05672dc36cab56b3ed54b880bc5932239ce1e3983aedf678d496ab7f27e0aa05',
 'results/E2236/producer_models.json.gz':'37a6bebc55f5cd7244f33ece60f1d563c2f97b5e5349c783a7c1dc3da3b4dc8e'}
HARD_SECONDS=1800;MEMORY_BYTES=768*1024**2;PAYLOAD_BYTES=64*1024**2;PACKAGE_BYTES=256*1024**2


def validate(spec,owned):
    assert spec['owned'] is owned and spec['status']==('OWNED_FROZEN' if owned else 'FROZEN_READY')
    sources=spec['sources'];order=spec['source_order'];out=spec['out'];directory=resolved(out)
    assert len(sources)==len(order)==2 and set(sources)==set(order) and len({resolved(p) for p in sources})==2
    assert not set(sources).intersection(spec['bindings'])
    if owned:
        root=resolved(spec['owned_root'])
        assert root.is_relative_to(ROOT/'results/preparation/20261121_prefix_near/owned')
        assert directory.is_relative_to(root) and directory!=root
        assert resolved(spec['layout']).is_relative_to(root) and spec['layout'] in spec['bindings']
        assert all(resolved(p).is_relative_to(root) and not resolved(p).is_relative_to(directory) for p in sources)
        assert not set(sources.values()).intersection(NATIVE_SOURCES.values())
        assert spec['source_role']=='OWNED_INVENTED_OBSERVED_PREFIX_NEAR'
    else:
        assert sources==NATIVE_SOURCES and re.fullmatch(r'E\d+',spec['id']) and out=='results/'+spec['id']
        assert spec['source_role']=='DERIVED_TRAIN_OBSERVED_PREFIX_NEAR'
    return sources,order,out,directory


def install_guard(spec,directory,admitted,hashing):
    metadata={resolved(spec)}
    def guard(event,args):
        if event!='open' or not args or not isinstance(args[0],(str,bytes,os.PathLike)):return
        p=Path(os.fsdecode(args[0])).resolve();mode=args[1]
        if isinstance(mode,str) and any(c in mode for c in 'wax+'):
            assert p.is_relative_to(directory),'Write outside new output root'
            if '+' not in mode and 'r' not in mode:return
        if p.is_relative_to(ROOT):
            assert p.suffix.lower() in ('.py','.pyc','.pyd','.dll') or p in metadata or p in admitted or p in hashing or p.is_relative_to(directory),'Unregistered body '+str(p)
    sys.addaudithook(guard)


def layout_paths(spec):
    return [spec['layout']] if spec['owned'] else ['data/metadata/folio_split.json','data/metadata/E005_development_folds.json']


def main():
    parser=argparse.ArgumentParser();parser.add_argument('phase',choices=('preflight','producer','auditor'))
    parser.add_argument('--spec',required=True);parser.add_argument('--freeze-commit',required=True);parser.add_argument('--owned',action='store_true');args=parser.parse_args()
    spec=load(args.spec);sources,order,out,directory=validate(spec,args.owned)
    admitted=set();hashing=set();install_guard(args.spec,directory,admitted,hashing)
    assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==args.freeze_commit
    assert hashlib.sha256(subprocess.check_output(['git','show',args.freeze_commit+':'+args.spec],cwd=ROOT)).hexdigest()==digest(args.spec)
    for p,h in spec['bindings'].items():
        hashing.add(resolved(p))
        try:assert digest(p)==h,p
        finally:hashing.remove(resolved(p))
    if args.phase=='preflight':print('PREFLIGHT_PASS',flush=True);return
    phase=args.phase;assert not resolved(out+'/'+phase+'_started.json').exists()
    write(out+'/'+phase+'_started.json',dict(pid=os.getpid(),freeze_commit=args.freeze_commit,owned=args.owned,started_unix=time.time()))
    peak=0;outputs={};consumed=[];metadata_reads=[]
    try:
        from tools import prefix_near_study as study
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
            parameters=[]
            for path in order:
                journal.write(encode(dict(path=path,sha256=sources[path],role=spec['source_role'])));journal.flush()
                admitted.add(resolved(path));consumed.append(path)
                try:parameters.append(read_archive(path,sources[path]))
                finally:admitted.remove(resolved(path))
                budget()
            def checkpoint(row):
                progress.write(encode(row));progress.flush();assert progress.tell()<5*1024**2;budget()
            data=study.evaluate(*parameters,shape['split'],shape['folds'],phase=='auditor',args.owned,budget,checkpoint)
            candidate=out+('/producer.json.gz' if phase=='producer' else '/auditor_candidate.json.gz')
            assert len(encode(data))<PAYLOAD_BYTES
            write(candidate,data,True);outputs[candidate]=digest(candidate)
            modelpath=out+'/'+phase+'_models.json.gz';write(modelpath,parameters[1],True);outputs[modelpath]=digest(modelpath)
            maximum=None
            if phase=='auditor':
                previous=load(out+'/producer_complete.json');assert previous['status']=='COMPLETE' and previous['freeze_commit']==args.freeze_commit
                producer=read_archive(out+'/producer.json.gz',previous['outputs'][out+'/producer.json.gz'])
                producer_comparable={k:v for k,v in producer.items() if k!='candidate_density_queries'}
                candidate_comparable={k:v for k,v in data.items() if k!='candidate_density_queries'}
                maximum=compare(producer_comparable,candidate_comparable)
                compare(read_archive(out+'/producer_models.json.gz',previous['outputs'][out+'/producer_models.json.gz']),parameters[1])
            budget();package=sum(p.stat().st_size for p in directory.rglob('*') if p.is_file());assert package<PACKAGE_BYTES
            receipt=dict(status='COMPLETE' if phase=='producer' else 'AUDIT_PASS',outcome=data['outcome'],owned=args.owned,
                outputs=outputs,seconds=time.perf_counter()-START,peak_working_set_bytes=peak,freeze_commit=args.freeze_commit,
                original_source_file_admissions=0 if args.owned else len(consumed),owned_source_file_admissions=len(consumed) if args.owned else 0,
                layout_metadata_reads=metadata_reads,maximum_audit_delta=maximum,original_parameters_changed=False,new_generation=False,
                original_full_score_maximum_delta=data['original_full_score_maximum_delta'],package_bytes=package,
                candidate_density_queries=data['candidate_density_queries'])
            write(out+'/'+phase+'_complete.json',receipt);print(json.dumps({k:v for k,v in receipt.items() if k!='outputs'}),flush=True)
    except BaseException as error:
        import traceback
        write(out+'/'+phase+'_original_failure.json',dict(status='FAILED',error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc(),seconds=time.perf_counter()-START,peak_working_set_bytes=peak,consumed=consumed))
        raise
if __name__=='__main__':main()
