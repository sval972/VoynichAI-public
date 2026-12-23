"""Full invented four-input transport; corpus archive copy-time JSON decodes0."""
import argparse,gzip,hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parents[1]
FRAME=R/'results/preparation/20261122_profile_policy/owned/20261122_0053'
MODEL=R/'results/preparation/20261121_prefix_near/owned/20261122_0009'
def sha(b):return hashlib.sha256(b).hexdigest()
def fake_rows(view,groups):
    # Same fullsize pure generator as E1678.fake_query; no historical entrypoint.
    count=307 if view=='ZL_EVA' else 702
    def word(i):return 'q'+''.join('abcde'[(i//5**j)%5] for j in range(5))+'y'
    for i in range(count):
        group=groups[i%len(groups)];page=group+'rv'[(i//len(groups))%2]
        n=6+int(i<180) if i<307 else 7+int(i<650)
        for j in range(n):
            w=word(i*7+j)
            yield dict(source_index=i+1,locus=f'{page}.{i+1}',index=j+1,page=page,group=group,
                base=list(w),role='UNUSED',q=False,y='UNUSED',excluded=False,analysis_role='validation')
def main():
    p=argparse.ArgumentParser();p.add_argument('--name',required=True);a=p.parse_args();assert a.name.replace('_','').isalnum()
    root=R/'results/preparation/20261122_all_fit_near/owned'/a.name;root.mkdir(parents=True,exist_ok=False)
    sources={};original={};order=[]
    for parent,oldname,newname in ((FRAME,'producer.json.gz','train_archive.json.gz'),(MODEL,'producer_models.json.gz','train_models.json.gz')):
        done=json.loads((parent/'study/producer_complete.json').read_text());v=json.loads((parent/'study/independent_verification.json').read_text())
        assert done['owned'] and done['status']=='COMPLETE' and v['status']=='PASS'
        old=parent/'study'/oldname;raw=old.read_bytes();rel=old.relative_to(R).as_posix();assert sha(raw)==done['outputs'][rel]
        dest=root/newname
        with dest.open('xb') as f:f.write(raw)
        name=dest.relative_to(R).as_posix();sources[name]=sha(raw);original[rel]=sha(raw);order.append(name)
    layout_raw=(FRAME/'layout.json').read_bytes()
    with (root/'inherited_layout_original.json').open('xb') as f:f.write(layout_raw)
    # One declared new OWNED metadata projection, not a corpus/archive decode.
    shape=json.loads(layout_raw);groups=['f'+str(400+i) for i in range(17)];pages=[g+s for g in groups for s in ('r','v')]
    assert not set(groups)&set(shape['split'])
    for g in groups:shape['split'][g]=dict(split='validation',pages=[g+'r',g+'v'])
    with (root/'layout.json').open('x',encoding='utf8') as f:json.dump(shape,f,indent=2,sort_keys=True)
    queries={}
    for view in ('ZL_EVA','IT_EVA'):
        raw=b''.join((json.dumps(x,separators=(',',':'))+'\n').encode() for x in fake_rows(view,groups));blob=gzip.compress(raw,mtime=0)
        dest=root/('invented_'+view+'.jsonl.gz')
        with dest.open('xb') as f:f.write(blob)
        queries[view]=dict(path=dest.relative_to(R).as_posix(),sha256=sha(blob))
    grant=dict(groups=groups,pages=pages,sources={x['path']:x['sha256'] for x in queries.values()},
        actual_protected_source=False,role='OWNED_INVENTED_TRANSPORT_NOT_PROTECTED',passes_per_file=dict(producer=1,auditor=1))
    with (root/'grant.json').open('x',encoding='utf8') as f:json.dump(grant,f,indent=2,sort_keys=True)
    receipt=root/'input_preparation_receipt.json'
    with receipt.open('x',encoding='utf8') as f:json.dump(dict(status='FOUR_OWNED_INPUTS_READY',train_sources=sources,train_source_order=order,
        original_emitted_outputs=original,query_sources=queries,query_generator='VERBATIM_EQUIVALENT_E1678_FAKE_QUERY',
        corpus_archive_semantic_decodes_during_copy=0,invented_layout_projection_decodes=1,
        inherited_layout_original_sha256=sha(layout_raw),derived_layout_sha256=sha((root/'layout.json').read_bytes()),
        original_layout_retained=True,native_TRAIN_or_VAL_body_reads=0,old_workers_or_input_passes_rerun=False),f,indent=2)
    bindings={}
    for folder in ('src','tools','tests'):
        for path in (R/folder).rglob('*.py'):
            if any(part in ('.venv','__pycache__') for part in path.parts):continue
            bindings[path.relative_to(R).as_posix()]=sha(path.read_bytes())
    paths=[receipt,root/'layout.json',root/'grant.json',root/'inherited_layout_original.json']+[R/name for name in (
        'experiments/20261122_ALL_FIT_NEAR_DECISION.md','experiments/20261122_ALL_FIT_NEAR_SOURCE_SCOPE_NOTE.md',
        'experiments/20261122_ALL_FIT_NEAR_PREPARATION2_CONTRACT.md','experiments/20261122_POST_NEAR_TRANSPORT_TRAIN_PRESELECTION.md',
        'reports/20261122_ALL_FIT_NEAR_PREPARATION1_REPORT.md','reports/RESEARCH_CYCLE16_REVIEW_20261122.md',
        'data/metadata/20261122_ALL_FIT_NEAR_ALLOWANCE_PREP1.json')]
    for path in (R/'data/metadata').glob('20261122_ALL_FIT_NEAR_*_HISTORY.json'):paths.append(path)
    for path in (R/'results/preparation/20261122_all_fit_near').glob('*'):
        if path.is_file():paths.append(path)
    for path in paths:bindings[path.relative_to(R).as_posix()]=sha(path.read_bytes())
    spec=dict(id='OWNED_ALL_FIT_NEAR_TRANSFER',owned=True,status='OWNED_FROZEN',owned_root=root.relative_to(R).as_posix(),
        out=(root/'study').relative_to(R).as_posix(),layout=(root/'layout.json').relative_to(R).as_posix(),grant=(root/'grant.json').relative_to(R).as_posix(),
        train_sources=sources,train_source_order=order,query_sources=queries,bindings=bindings,role='OWNED_INVENTED_TRANSPORT_NOT_PROTECTED',independent_confirmation=False,
        baseline_owned_train_archive_admissions=4,baseline_owned_query_archive_admissions=4,baseline_owned_metadata_decodes=6,
        preparation_invented_layout_projection_decodes=1,one_owned_technical_recovery_total=True,protected_admissions=0,
        hard_seconds=1200,memory_bytes=768*1024**2,main_bytes=16*1024**2,seal_bytes=32*1024**2,package_bytes=128*1024**2)
    with (root/'owned_spec.json').open('x',encoding='utf8') as f:json.dump(spec,f,indent=2,sort_keys=True)
    print(json.dumps(dict(status='OWNED_SPEC_READY',path=(root/'owned_spec.json').relative_to(R).as_posix(),bindings=len(bindings),actual_TRAIN_VAL_body_reads=0)))
if __name__=='__main__':main()
