"""New emitted-output bytecopy for the inherited policy-capacity purpose."""
import argparse,hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parents[1];OLD=R/'results/preparation/20261121_prefix_near/owned/20261122_0009'
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    p=argparse.ArgumentParser();p.add_argument('--name',required=True);a=p.parse_args();assert a.name.replace('_','').isalnum()
    root=R/'results/preparation/20261122_profile_policy/owned'/a.name;root.mkdir(parents=True,exist_ok=False)
    done=json.loads((OLD/'study/producer_complete.json').read_text());v=json.loads((OLD/'study/independent_verification.json').read_text())
    assert done['owned'] and done['status']=='COMPLETE' and v['status']=='PASS' and v['totals']==dict(fits=10,words=17676,records=2257)
    old=OLD/'study/producer.json.gz';raw=old.read_bytes();oldrel=old.relative_to(R).as_posix();assert sha(raw)==done['outputs'][oldrel]
    assert sha(raw)=='f63b38ab82901b93de2f896638851b82a05f3778082ca2710becc550a3d7ee8c'
    dest=root/'archive.json.gz'
    with dest.open('xb') as f:f.write(raw)
    with (root/'layout.json').open('xb') as f:f.write((OLD/'layout.json').read_bytes())
    sources={dest.relative_to(R).as_posix():sha(raw)};receipt=root/'input_preparation_receipt.json'
    with receipt.open('x',encoding='utf8') as f:json.dump(dict(status='OWNED_ONLY_BYTE_COPY_READY',sources=sources,
        original_emitted_outputs={oldrel:sha(raw)},archive_semantic_decodes_during_copy=0,old_entrypoints_executed=False,
        native_modelpacket_classdefinition_protected_raw_image_external_reads=0,source_identity_reuse_not_independence=True),f,indent=2)
    bindings={}
    for folder in ('src','tools','tests'):
        for path in (R/folder).rglob('*.py'):
            if any(part in ('.venv','__pycache__') for part in path.parts):continue
            bindings[path.relative_to(R).as_posix()]=sha(path.read_bytes())
    paths=[root/'layout.json',receipt]+[R/name for name in ('experiments/20261122_PROFILE_POLICY_DECISION.md',
        'experiments/20261122_PROFILE_POLICY_SOURCE_SCOPE_NOTE.md','experiments/20261122_PROFILE_POLICY_PREPARATION2_CONTRACT.md',
        'reports/20261122_PROFILE_POLICY_PREPARATION1_REPORT.md','data/metadata/20261122_PROFILE_POLICY_MAIN_HISTORY.json',
        'data/metadata/20261122_PROFILE_POLICY_ALLOWANCE_PREP1.json')]
    for path in paths:bindings[path.relative_to(R).as_posix()]=sha(path.read_bytes())
    spec=dict(id='OWNED_PROFILE_POLICY_CAPACITY',owned=True,status='OWNED_FROZEN',owned_root=root.relative_to(R).as_posix(),
        out=(root/'study').relative_to(R).as_posix(),layout=(root/'layout.json').relative_to(R).as_posix(),
        source_role='OWNED_INVENTED_PROFILE_POLICY_CAPACITY',sources=sources,source_order=list(sources),bindings=bindings,
        baseline_archive_admissions=2,baseline_invented_layout_decodes=3,conditional_archive_admissions=2,conditional_layout_decodes=3,
        one_technical_recovery_per_phase=True,hard_seconds=300,memory_bytes=384*1024**2,main_bytes=64*1024**2,package_bytes=128*1024**2,
        native_admissions=0,new_generation=False,component_probabilities_inherited_not_recertified=True)
    with (root/'owned_spec.json').open('x',encoding='utf8') as f:json.dump(spec,f,indent=2,sort_keys=True)
    print(json.dumps(dict(status='OWNED_SPEC_READY',path=(root/'owned_spec.json').relative_to(R).as_posix(),bindings=len(bindings),native_reads=0)))
if __name__=='__main__':main()
