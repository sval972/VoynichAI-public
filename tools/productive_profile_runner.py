"""Strict registered native/owned dispatch with durable receipts and source guards."""
import argparse
import gzip
import hashlib
import json
import os
import re
from pathlib import Path
import subprocess
import sys
import time

PROCESS_STARTED=time.perf_counter()
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
NATIVE_SOURCES={
 'results/E2234/producer.json.gz':'5a4fee145311ce2cf71ce8d10e284f37d1d24df53cec35ae938f6ae3d73b96c2',
 'results/E2234/producer_models.json.gz':'6b22eb582443409cb9981017c5c9edcc27a74253eaf33843fa2e2a98f3ada785'}
HARD_SECONDS=12000
MEMORY_BYTES=768*1024**2
PAYLOAD_BYTES=64*1024**2
GENERATION_BYTES=128*1024**2
PACKAGE_BYTES=512*1024**2


def encode(value):
    return (json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False)+'\n').encode()


def resolved(path):
    result=(ROOT/path).resolve()
    assert result.is_relative_to(ROOT)
    return result


def digest(path):
    return hashlib.sha256(resolved(path).read_bytes()).hexdigest()


def load(path):
    return json.loads(resolved(path).read_text(encoding='utf-8-sig'))


def write(path,value,compressed=False):
    data=encode(value)
    if compressed:data=gzip.compress(data,mtime=0)
    target=resolved(path);target.parent.mkdir(parents=True,exist_ok=True)
    with target.open('xb') as f:f.write(data)


def compare(a,b,path='root',maximum=None):
    maximum=[0.,'start'] if maximum is None else maximum
    if isinstance(a,dict):
        assert isinstance(b,dict) and set(a)==set(b),path
        for key in a:compare(a[key],b[key],path+'.'+key,maximum)
    elif isinstance(a,(list,tuple)):
        assert isinstance(b,(list,tuple)) and len(a)==len(b),path
        for i,(x,y) in enumerate(zip(a,b)):compare(x,y,path+'.'+str(i),maximum)
    elif isinstance(a,float) or isinstance(b,float):
        assert isinstance(a,(int,float)) and isinstance(b,(int,float)),path
        delta=abs(a-b)
        assert delta<1e-8,path+' numeric discrepancy'
        if delta>maximum[0]:maximum[:]=[delta,path]
    else:
        assert type(a)==type(b) and a==b,path
    return maximum


def read_archive(path,expected):
    raw=resolved(path).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==expected and len(raw)<PAYLOAD_BYTES
    with gzip.GzipFile(fileobj=__import__('io').BytesIO(raw)) as f:data=f.read(PAYLOAD_BYTES+1)
    assert len(data)<PAYLOAD_BYTES
    return json.loads(data)


def validate_sources(spec,owned):
    assert spec['owned'] is owned
    assert spec['status']==('OWNED_FROZEN' if owned else 'FROZEN_READY')
    sources=spec['sources'];out=spec['out'];out_path=resolved(out)
    order=spec.get('source_order',list(sources))
    assert len(sources)==2 and len(order)==2 and set(order)==set(sources)
    assert len({resolved(p) for p in sources})==2
    assert not set(sources).intersection(spec['bindings'])
    if owned:
        assert spec['source_role']=='OWNED_INVENTED_PRODUCTIVE_PROFILE_HURDLE'
        owned_root=resolved(spec['owned_root'])
        assert owned_root.is_relative_to(ROOT/'results/preparation/20261121_profile_hurdle/owned')
        assert out_path.is_relative_to(owned_root) and '/owned/' in out
        assert resolved(spec['layout']).is_relative_to(owned_root)
        assert not set(sources).intersection(NATIVE_SOURCES)
        assert not set(sources.values()).intersection(NATIVE_SOURCES.values())
        assert all(resolved(p).is_relative_to(owned_root) and not resolved(p).is_relative_to(out_path) for p in sources)
    else:
        assert re.fullmatch(r'E\d+',spec['id'])
        assert sources==NATIVE_SOURCES and out=='results/'+spec['id']
        assert spec['source_role']=='DERIVED_TRAIN_PRODUCTIVE_PROFILE_HURDLE'
    class_path=resolved(spec['class_definition'])
    assert class_path in {resolved(p) for p in spec['bindings']}
    if owned:
        assert class_path.is_relative_to(owned_root)
    else:
        assert spec['class_definition']=='results/preparation/20261121_profile_hurdle/classgroup_definition.json'
        assert spec['bindings'][spec['class_definition']]=='812017be416b09d4f54c3eb675991635c5cc97ba5087a236af699e9d64f38c30'
    return sources,out,out_path,order


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('phase',choices=('preflight','producer','auditor'))
    parser.add_argument('--spec',required=True)
    parser.add_argument('--freeze-commit',required=True)
    parser.add_argument('--owned',action='store_true')
    args=parser.parse_args()
    assert args.spec.endswith(('_spec.json','_registration.json'))
    assert resolved(args.spec).is_relative_to(ROOT/'data/metadata') or resolved(args.spec).is_relative_to(ROOT/'results/preparation/20261121_profile_hurdle/owned')
    spec=load(args.spec)
    sources,out,out_path,source_order=validate_sources(spec,args.owned)
    admitted=set();hashing=set()
    metadata={resolved(args.spec),resolved(spec['class_definition'])}
    if args.owned:metadata.add(resolved(spec['layout']))
    else:metadata.update((ROOT/'data/metadata/folio_split.json',ROOT/'data/metadata/E005_development_folds.json'))
    def guard(event,arguments):
        if event!='open' or not arguments or not isinstance(arguments[0],(str,bytes,os.PathLike)):return
        mode=arguments[1]
        p=Path(os.fsdecode(arguments[0])).resolve()
        if isinstance(mode,str) and any(c in mode for c in 'wax+'):
            assert p.is_relative_to(out_path),'Worker write outside its registered output'
            if '+' not in mode and 'r' not in mode:return
        if p.is_relative_to(ROOT):
            assert (p.suffix.lower() in ('.py','.pyc','.pyd','.dll') or p in metadata or p in admitted or
                    p in hashing or p.is_relative_to(out_path)),'Unregistered body read: '+str(p)
    sys.addaudithook(guard)
    assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==args.freeze_commit
    frozen_spec=subprocess.check_output(['git','show',args.freeze_commit+':'+args.spec],cwd=ROOT)
    assert hashlib.sha256(frozen_spec).hexdigest()==digest(args.spec),'Frozen registration metadata changed'
    for path,expected in spec['bindings'].items():
        hashing.add(resolved(path))
        try:assert digest(path)==expected,path
        finally:hashing.remove(resolved(path))
    if args.phase=='preflight':
        print('PREFLIGHT_PASS',flush=True);return
    phase=args.phase
    assert not resolved(out+'/'+phase+'_started.json').exists(),'Phase already admitted/closed'
    write(out+'/'+phase+'_started.json',dict(pid=os.getpid(),started_unix=time.time(),
        freeze_commit=args.freeze_commit,owned=args.owned,source_role=spec['source_role']))
    consumed=[];outputs={};peak=0;generation_bytes=0;sealed=[]
    try:
        from tools import productive_profile_study as study
        from tools.prepare_unit_edit_reference import working_set
        def budget():
            nonlocal peak
            peak=max(peak,working_set())
            assert peak<MEMORY_BYTES and time.perf_counter()-PROCESS_STARTED<HARD_SECONDS,'phase time/memory bound'
        layout=load(spec['layout']) if args.owned else dict(split=load('data/metadata/folio_split.json'),
            folds=load('data/metadata/E005_development_folds.json')['folds'])
        with resolved(out+'/'+phase+'_source_journal.jsonl').open('xb') as journal, resolved(out+'/'+phase+'_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row));progress.flush()
                assert progress.tell()<5*1024**2
                budget()
            parameters=[]
            class_path=spec['class_definition']
            assert digest(class_path)==spec['bindings'][class_path]
            journal.write(encode(dict(path=class_path,sha256=spec['bindings'][class_path],role='CAPTURED_TRAIN_PROFILE_CLASSGROUP_DEFINITION')));journal.flush()
            classes=load(class_path)
            for path in source_order:
                expected=sources[path]
                assert path not in consumed
                journal.write(encode(dict(path=path,sha256=expected,role=spec['source_role'])));journal.flush()
                consumed.append(path);admitted.add(resolved(path))
                try:parameters.append(read_archive(path,expected))
                finally:admitted.remove(resolved(path))
                budget()
            def seal(value):
                assert not sealed and len(encode(value))<PAYLOAD_BYTES
                sealed.append(value)
                path=out+'/'+phase+'_models.json.gz';write(path,value,True);outputs[path]=digest(path)
                if phase=='auditor':
                    previous=load(out+'/producer_model_seal.json')
                    assert previous['freeze_commit']==args.freeze_commit and previous['sources']==sources
                    p=out+'/producer_models.json.gz'
                    compare(read_archive(p,previous['outputs'][p]),value,'models')
                write(out+'/'+phase+'_model_seal.json',dict(freeze_commit=args.freeze_commit,sources=sources,
                    outputs={path:outputs[path]},original_parameters_changed=False,new_profile_priors=value['new_profile_priors']))
                checkpoint(dict(stage='MODEL_DEFINITIONS_SEALED'))
            def save_cohort(view,group,mode,draw,texts):
                nonlocal generation_bytes
                generation_bytes+=len(encode(texts))
                assert generation_bytes<GENERATION_BYTES
                key='/'.join((view,group,mode,str(draw)))
                path=out+'/generation/'+phase+'/'+key+'.json.gz'
                assert resolved(path).is_relative_to(out_path)
                write(path,texts,True);outputs[path]=digest(path)
                return dict(key=key,sha256=outputs[path])
            result=study.evaluate(*parameters,layout['split'],layout['folds'],phase=='auditor',args.owned,
                                  budget,checkpoint,seal,save_cohort,class_definition=classes)
        assert len(sealed)==1 and len(encode(result))<PAYLOAD_BYTES
        path=out+('/auditor_candidate.json.gz' if phase=='auditor' else '/producer.json.gz')
        write(path,result,True);outputs[path]=digest(path)
        receipt=dict(status='COMPLETE',freeze_commit=args.freeze_commit,owned=args.owned,
            outcome=result['outcome'],sources_consumed=consumed,outputs=outputs,
            original_source_file_admissions=0 if args.owned else len(consumed),
            owned_source_file_admissions=len(consumed) if args.owned else 0,
            captured_class_definition_reads=1,
            generated_uncompressed_bytes=generation_bytes)
        if phase=='auditor':
            previous=load(out+'/producer_complete.json')
            assert previous['freeze_commit']==args.freeze_commit and previous['sources_consumed']==consumed
            for path,expected in previous['outputs'].items():assert digest(path)==expected,path
            p=out+'/producer.json.gz'
            maximum=compare(read_archive(p,previous['outputs'][p]),result)
            p=out+'/producer_models.json.gz'
            compare(read_archive(p,previous['outputs'][p]),sealed[0],'models',maximum)
            receipt.update(status='AUDIT_PASS',maximum_audit_delta=maximum)
        assert sum(p.stat().st_size for p in out_path.rglob('*') if p.is_file())<PACKAGE_BYTES
        budget();receipt.update(seconds=time.perf_counter()-PROCESS_STARTED,peak_working_set_bytes=peak)
        write(out+'/'+phase+'_complete.json',receipt)
        print(json.dumps({k:v for k,v in receipt.items() if k!='outputs'}),flush=True)
    except BaseException as error:
        import traceback
        write(out+'/'+phase+'_original_failure.json',dict(status='FAILED',error_type=type(error).__name__,
            error=str(error),traceback=traceback.format_exc(),sources_consumed=consumed,
            seconds=time.perf_counter()-PROCESS_STARTED,peak_working_set_bytes=peak))
        raise


if __name__=='__main__':main()
