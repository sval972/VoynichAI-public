"""New byte copies of qualified EMITTED invented evidence; no archive JSON parse."""
import argparse,hashlib,json,os,subprocess,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1]
OLD=R/'results/preparation/20261122_common_near/owned/20261122_0234_delivery1'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    p=argparse.ArgumentParser();p.add_argument('--plan',required=True);p.add_argument('--freeze-commit',required=True);a=p.parse_args()
    plan=json.loads((R/a.plan).read_text());assert plan['status']=='FROZEN_OWNED_BINARY_COPY_PLAN'
    assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()==a.freeze_commit
    assert hashlib.sha256(subprocess.check_output(['git','show',a.freeze_commit+':'+a.plan],cwd=R)).hexdigest()==sha(R/a.plan)
    for path,h in plan['bindings'].items():assert sha(R/path)==h,path
    root=R/plan['out'];assert root.is_relative_to(R/'results/preparation/20261122_gate_oracle/owned');root.mkdir(parents=True,exist_ok=False)
    metadata={OLD/'study/producer_complete.json',OLD/'study/independent_verification.json'}
    originals={OLD/'study/producer.json.gz',OLD/'study/producer_models.json.gz',OLD/'layout.json'};hashing=set()
    def guard(event,args):
        if event!='open' or not args or not isinstance(args[0],(str,bytes,os.PathLike)):return
        path=Path(os.fsdecode(args[0])).resolve();mode=args[1]
        if isinstance(mode,str) and any(c in mode for c in 'wax+'):
            assert path.is_relative_to(root)
            if '+' not in mode and 'r' not in mode:return
        if path.is_relative_to(R):assert path.suffix.lower() in ('.py','.pyc','.pyd','.dll') or path in originals or path in metadata or path in hashing or path.is_relative_to(root),'Unregistered body '+str(path)
    sys.addaudithook(guard)
    producer=json.loads((OLD/'study/producer_complete.json').read_text());verified=json.loads((OLD/'study/independent_verification.json').read_text())
    assert producer['owned'] and producer['status']=='COMPLETE' and verified['status']=='PASS' and verified['panels']==4
    assert all(x['records']==682 and x['groups']==43 for x in verified['unique_matched_totals'].values())
    sources={};order=[];parents={}
    for oldname,newname in [('producer.json.gz','archive.json.gz'),('producer_models.json.gz','models.json.gz')]:
        src=OLD/'study'/oldname;raw=src.read_bytes();h=hashlib.sha256(raw).hexdigest();oldrel=src.relative_to(R).as_posix()
        assert producer['outputs'][oldrel]==plan['emitted_sources'][oldrel]==h
        dest=root/newname
        with dest.open('xb') as f:f.write(raw)
        assert sha(dest)==h;sources[dest.relative_to(R).as_posix()]=h;order.append(dest.relative_to(R).as_posix());parents[oldrel]=h
    raw=(OLD/'layout.json').read_bytes();assert hashlib.sha256(raw).hexdigest()==plan['layout_sha256']
    with (root/'layout.json').open('xb') as f:f.write(raw)
    receipt=dict(status='NEW_OWNED_BINARY_COPIES_READY',sources=sources,source_order=order,emitted_parent_sources=parents,archive_binarycopy_reads=2,archive_semantic_decodes=0,layout_binarycopy_reads=1,layout_semantic_decodes=0,parent_completion_metadata_decodes=2,native_or_protected_source_admissions=0,old_source_input_passes_or_workers_reopened=False,original_fixture_rows=2257,original_fixture_words=17676,original_common_geometry=verified['unique_matched_totals'])
    with (root/'input_preparation_receipt.json').open('x',encoding='utf8') as f:json.dump(receipt,f,indent=2)
    bindings={};paths=[]
    for folder in ('src','tools','tests'):paths.extend(p for p in (R/folder).rglob('*.py') if not any(x in ('.venv','__pycache__') for x in p.parts))
    paths.extend(p for p in (R/'results/preparation/20261122_gate_oracle').glob('*') if p.is_file())
    paths.extend((R/'experiments').glob('20261122_GATE_ORACLE_*'));paths.extend((R/'reports').glob('20261122_GATE_ORACLE_*'));paths.extend((R/'data/metadata').glob('20261122_GATE_ORACLE_*'))
    paths.extend([root/'layout.json',root/'input_preparation_receipt.json',R/a.plan,R/'reports/RESEARCH_CYCLE17_REVIEW_20261122.md'])
    for path in paths:
        if not path.is_file():continue
        hashing.add(path.resolve())
        try:bindings[path.relative_to(R).as_posix()]=sha(path)
        finally:hashing.remove(path.resolve())
    spec=dict(id='OWNED_GATE_ORACLE_NEAR',owned=True,status='OWNED_FROZEN',owned_root=root.relative_to(R).as_posix(),out=(root/'study').relative_to(R).as_posix(),layout=(root/'layout.json').relative_to(R).as_posix(),sources=sources,source_order=order,bindings=bindings,role='DERIVED_TRAIN_GATE_ORACLE_NEAR',baseline_owned_archive_admissions=4,conditional_owned_archive_admissions=2,baseline_owned_layout_decodes=3,conditional_owned_layout_decodes=1,one_pure_technical_correction_total=True,technical_corrections_used=0,hard_seconds=1200,memory_bytes=768*1024**2,main_bytes=32*1024**2,seal_bytes=32*1024**2,package_bytes=128*1024**2)
    with (root/'owned_spec.json').open('x',encoding='utf8') as f:json.dump(spec,f,indent=2,sort_keys=True)
    print(json.dumps(dict(status='OWNED_SPEC_READY',spec=(root/'owned_spec.json').relative_to(R).as_posix(),bindings=len(bindings),archive_semantic_decodes_at_copy=0,native_or_protected_source_admissions=0)))
if __name__=='__main__':main()
