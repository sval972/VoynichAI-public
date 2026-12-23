"""Finish failed builder delivery from its NEW outputs; original archive reads0."""
import hashlib,json,os,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1];PREP=R/'results/preparation/20261122_common_near';OLD=PREP/'owned/20261122_0234';NEW=PREP/'owned/20261122_0234_delivery1'
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    assert not NEW.exists() and not (OLD/'owned_spec.json').exists()
    permitted_metadata={OLD/'input_preparation_receipt.json',OLD/'builder_original_failure.json'}
    copyfiles={OLD/n for n in ('train_archive.json.gz','train_models.json.gz','layout.json')}
    hashing=set()
    def guard(event,args):
        if event!='open' or not args or not isinstance(args[0],(str,bytes,os.PathLike)):return
        p=Path(os.fsdecode(args[0])).resolve();mode=args[1]
        if isinstance(mode,str) and any(c in mode for c in 'wax+'):
            assert p.is_relative_to(NEW)
            if '+' not in mode and 'r' not in mode:return
        if p.is_relative_to(R):assert p.suffix.lower() in ('.py','.pyc','.pyd','.dll') or p in permitted_metadata or p in copyfiles or p in hashing or p.is_relative_to(NEW),'Unregistered body '+str(p)
    sys.addaudithook(guard)
    receipt=json.loads((OLD/'input_preparation_receipt.json').read_text());failure=json.loads((OLD/'builder_original_failure.json').read_text())
    assert receipt['status']=='OWNED_INPUTS_READY' and receipt['native_or_protected_admissions']==0 and failure['source_archive_admissions']==1
    NEW.mkdir();sources={};order=[]
    for name in ('train_archive.json.gz','train_models.json.gz','layout.json'):
        p=OLD/name;raw=p.read_bytes();h=sha(raw)
        if name.endswith('.gz'):assert receipt['sources'][p.relative_to(R).as_posix()]==h
        else:assert h=='d4d89acc1d2f5736ecbcbce401407cc24b865a9c4aece548ef4efdb6a5759382'
        dest=NEW/name
        with dest.open('xb') as f:f.write(raw)
        assert sha(dest.read_bytes())==h
        if name.endswith('.gz'):sources[dest.relative_to(R).as_posix()]=h;order.append(dest.relative_to(R).as_posix())
    correction=dict(status='OUTPUT_ONLY_DELIVERY_CORRECTION_COMPLETE',technical_corrections_used=1,remaining_corrections=0,original_archives_opened=0,emitted_invented_archive_binarycopy_reads=2,layout_binarycopy_reads=1,archive_semantic_decodes=0,native_or_protected_sources=0,old_builder_rerun=False,original_builder_source_admissions_preserved=1,input_bytes_identical=True,science_data_caps_unchanged=True,source_producer_incomplete_not_audited=True,sources=sources,source_order=order)
    with (NEW/'delivery_correction_receipt.json').open('x',encoding='utf8') as f:json.dump(correction,f,indent=2)
    bindings={}
    paths=[]
    for folder in ('src','tools','tests'):
        paths.extend(p for p in (R/folder).rglob('*.py') if not any(x in ('.venv','__pycache__') for x in p.parts))
    paths.extend(p for p in PREP.rglob('*') if p.is_file() and not p.is_relative_to(NEW))
    paths.extend((R/'experiments').glob('20261122_COMMON_NEAR_*'))
    paths.extend((R/'reports').glob('20261122_COMMON_NEAR_*'))
    paths.extend((R/'data/metadata').glob('20261122_COMMON_NEAR_*'))
    paths.extend([R/'experiments/20261122_POST_NEAR_TRANSPORT_TRAIN_PRESELECTION.md',NEW/'layout.json',NEW/'delivery_correction_receipt.json'])
    for p in paths:
        if not p.is_file():continue
        # Explicit hashing-only access to code/preparation/registered metadata;
        # paths above exclude all actual native sources and original seal.
        hashing.add(p.resolve())
        try:bindings[p.relative_to(R).as_posix()]=sha(p.read_bytes())
        finally:hashing.remove(p.resolve())
    assert not set(sources)&set(bindings)
    spec=dict(id='OWNED_COMMON_CROSSED_PREFIX_NEAR',owned=True,status='OWNED_FROZEN',owned_root=NEW.relative_to(R).as_posix(),out=(NEW/'study').relative_to(R).as_posix(),layout=(NEW/'layout.json').relative_to(R).as_posix(),sources=sources,source_order=order,bindings=bindings,role='DERIVED_TRAIN_COMMON_CROSSED_PREFIX_NEAR',baseline_owned_archive_admissions=4,baseline_owned_layout_decodes=3,original_builder_source_admissions=1,technical_corrections_used=1,remaining_corrections=0,conditional_source_passes_retired=True,hard_seconds=1200,memory_bytes=768*1024**2,main_bytes=32*1024**2,seal_bytes=32*1024**2,package_bytes=128*1024**2)
    with (NEW/'owned_spec.json').open('x',encoding='utf8') as f:json.dump(spec,f,indent=2,sort_keys=True)
    print(json.dumps(dict(status='OWNED_SPEC_READY_DELIVERY1',spec=(NEW/'owned_spec.json').relative_to(R).as_posix(),bindings=len(bindings),original_archive_reads=0,remaining_corrections=0)))
if __name__=='__main__':main()
