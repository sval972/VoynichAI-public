"""New byte copies of emitted invented evidence, no archive semantic reads."""
import argparse,hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parents[1]
OLD=R/'results/preparation/20261121_profile_cell/owned/20261121_2104'
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    p=argparse.ArgumentParser();p.add_argument('--name',required=True);a=p.parse_args();assert a.name.replace('_','').isalnum()
    root=R/'results/preparation/20261121_prefix_near/owned'/a.name;root.mkdir(parents=True,exist_ok=False)
    done=json.loads((OLD/'study/producer_complete.json').read_text());v=json.loads((OLD/'study/independent_verification.json').read_text())
    assert done['owned'] and done['status']=='COMPLETE' and v['status']=='PASS' and v['words']==17676
    sources={};original={}
    for oldname,newname in (('producer.json.gz','archive.json.gz'),('producer_models.json.gz','models.json.gz')):
        old=OLD/'study'/oldname;raw=old.read_bytes();rel=old.relative_to(R).as_posix();assert sha(raw)==done['outputs'][rel]
        dest=root/newname
        with dest.open('xb') as f:f.write(raw)
        sources[dest.relative_to(R).as_posix()]=sha(raw);original[rel]=sha(raw)
    with (root/'layout.json').open('xb') as f:f.write((OLD/'layout.json').read_bytes())
    receipt=root/'input_preparation_receipt.json'
    with receipt.open('x',encoding='utf8') as f:json.dump(dict(status='OWNED_ONLY_BYTE_COPIES_READY',sources=sources,original_emitted_outputs=original,
        original_root=OLD.relative_to(R).as_posix(),old_entrypoints_executed=False,archive_semantic_decodes_during_copy=0,
        native_class_definition_protected_raw_image_external_reads=0,source_identity_reuse_not_independence=True),f,indent=2)
    bindings={}
    for folder in ('src','tools','tests'):
        for path in (R/folder).rglob('*.py'):
            if any(part in ('.venv','__pycache__') for part in path.parts):continue
            bindings[path.relative_to(R).as_posix()]=sha(path.read_bytes())
    paths=[root/'layout.json',receipt]+[R/name for name in (
        'experiments/20261121_PREFIX_NEAR_DECISION.md','experiments/20261121_PREFIX_NEAR_SOURCE_SCOPE_NOTE.md',
        'experiments/20261121_PREFIX_NEAR_PREPARATION2_CONTRACT.md','reports/20261121_PREFIX_NEAR_PREPARATION1_REPORT.md',
        'reports/RESEARCH_CYCLE15_REVIEW_20261121.md','data/metadata/20261121_PREFIX_NEAR_MAIN_HISTORY.json',
        'data/metadata/20261121_PREFIX_NEAR_MODELS_HISTORY.json','data/metadata/20261121_PREFIX_NEAR_ALLOWANCE_PREP1.json')]
    for path in paths:bindings[path.relative_to(R).as_posix()]=sha(path.read_bytes())
    spec=dict(id='OWNED_OBSERVED_PREFIX_NEAR',owned=True,status='OWNED_FROZEN',owned_root=root.relative_to(R).as_posix(),
        out=(root/'study').relative_to(R).as_posix(),layout=(root/'layout.json').relative_to(R).as_posix(),
        source_role='OWNED_INVENTED_OBSERVED_PREFIX_NEAR',sources=sources,source_order=list(sources),bindings=bindings,
        baseline_archive_admissions=4,baseline_invented_layout_decodes=3,conditional_archive_admissions=4,conditional_layout_decodes=3,
        one_technical_recovery_per_phase=True,hard_seconds=1800,memory_bytes=768*1024**2,main_bytes=64*1024**2,
        package_bytes=256*1024**2,native_admissions=0,new_generation=False)
    with (root/'owned_spec.json').open('x',encoding='utf8') as f:json.dump(spec,f,indent=2,sort_keys=True)
    print(json.dumps(dict(status='OWNED_SPEC_READY',path=(root/'owned_spec.json').relative_to(R).as_posix(),bindings=len(bindings),native_reads=0)))
if __name__=='__main__':main()
