"""Prepare new byte copies of emitted invented cell-attribution evidence."""
import argparse,hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parents[1]
OLD=R/'results/preparation/20261121_profile_cell/owned/20261121_2104'
def sha(raw):return hashlib.sha256(raw).hexdigest()
def main():
    p=argparse.ArgumentParser();p.add_argument('--name',required=True);args=p.parse_args();assert args.name.replace('_','').isalnum()
    root=R/'results/preparation/20261121_profile_factor/owned'/args.name;root.mkdir(parents=True,exist_ok=False)
    receipt=json.loads((OLD/'study/producer_complete.json').read_text());checked=json.loads((OLD/'study/independent_verification.json').read_text())
    assert receipt['owned'] and receipt['status']=='COMPLETE' and checked['status']=='PASS' and checked['words']==17676
    sources={};original={}
    for oldname,newname in (('producer.json.gz','archive.json.gz'),('producer_models.json.gz','models.json.gz')):
        old=OLD/'study'/oldname;raw=old.read_bytes();rel=old.relative_to(R).as_posix();assert sha(raw)==receipt['outputs'][rel]
        dest=root/newname
        with dest.open('xb') as f:f.write(raw)
        sources[dest.relative_to(R).as_posix()]=sha(raw);original[rel]=sha(raw)
    raw=(OLD/'layout.json').read_bytes()
    with (root/'layout.json').open('xb') as f:f.write(raw)
    copied=dict(status='OWNED_ONLY_BYTE_COPIES_READY',sources=sources,original_emitted_outputs=original,
        original_root=OLD.relative_to(R).as_posix(),old_entrypoints_executed=False,archive_semantic_decodes_during_copy=0,
        binary_archive_copies=2,layout_binary_copies=1,native_or_class_definition_reads=0)
    receiptpath=root/'input_preparation_receipt.json'
    with receiptpath.open('x',encoding='utf8') as f:json.dump(copied,f,indent=2)
    bindings={}
    for folder in ('src','tools','tests'):
        for path in (R/folder).rglob('*.py'):
            if any(part in ('.venv','__pycache__') for part in path.parts):continue
            bindings[path.relative_to(R).as_posix()]=sha(path.read_bytes())
    for path in (root/'layout.json',receiptpath,R/'experiments/PROFILE_FACTOR_CROSSOVER_DRAFT.md',
        R/'experiments/20261121_PROFILE_FACTOR_CROSSOVER_DECISION.md',R/'experiments/20261121_PROFILE_FACTOR_PREPARATION2_CONTRACT.md',
        R/'reports/20261121_PROFILE_FACTOR_PREPARATION1_REPORT.md',R/'results/preparation/20261121_profile_factor/preparation1_receipt.json',
        R/'results/preparation/20261121_profile_factor/constructed_sensitivity_trials.json',R/'results/preparation/20261121_profile_factor/weak_fixture_original_failure.txt',
        R/'results/preparation/20261121_profile_factor/test_profile_factor_study_initial_weak_assumption.py'):
        bindings[path.relative_to(R).as_posix()]=sha(path.read_bytes())
    spec=dict(id='OWNED_PROFILE_FACTOR',owned=True,status='OWNED_FROZEN',owned_root=root.relative_to(R).as_posix(),out=(root/'study').relative_to(R).as_posix(),
        layout=(root/'layout.json').relative_to(R).as_posix(),source_role='OWNED_INVENTED_PROFILE_FACTOR_CROSSOVER',sources=sources,source_order=list(sources),bindings=bindings,
        baseline_archive_admissions=4,baseline_invented_layout_decodes=3,conditional_archive_admissions=4,conditional_layout_decodes=3,
        one_technical_recovery_per_phase=True,hard_seconds=12000,memory_bytes=768*1024**2,main_bytes=64*1024**2,
        raw_generation_bytes=128*1024**2,package_bytes=512*1024**2,expected_generated_cohorts=3344,expected_selected_replays=176,native_admissions=0,
        first_complete_cohort_gate=dict(cohorts=176,assessment_reserve_seconds=600,conservative_multiplier=1.5,complete_draws_per_law=19))
    with (root/'owned_spec.json').open('x',encoding='utf8') as f:json.dump(spec,f,indent=2,sort_keys=True)
    print(json.dumps(dict(status='OWNED_SPEC_READY',path=(root/'owned_spec.json').relative_to(R).as_posix(),bindings=len(bindings),native_reads=0)))
if __name__=='__main__':main()
