"""Single owned producer schema/delivery recovery; original draws stay intact."""
import hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parents[1];PREP=R/'results/preparation/20261121_profile_factor'
OLD=PREP/'owned/20261121_2206';NEW=PREP/'owned/20261121_2206_recovery1'
def sha(raw):return hashlib.sha256(raw).hexdigest()
def main():
    oldspec=json.loads((OLD/'owned_spec.json').read_text());record=json.loads((PREP/'recovery_records/original_failure_and_partials.json').read_text())
    assert record['original_failure']['error_type']=='KeyError' and record['original_failure']['error']=="'records'"
    assert len(record['original_generated_partials'])==3344
    assert json.loads((PREP/'recovery_records/unchanged_science_receipt.json').read_text())['status']=='PASS'
    NEW.mkdir(parents=True,exist_ok=False);sources={};aliases={}
    for oldpath,h in oldspec['sources'].items():
        raw=(R/oldpath).read_bytes();assert sha(raw)==h
        dest=NEW/Path(oldpath).name
        with dest.open('xb') as f:f.write(raw)
        sources[dest.relative_to(R).as_posix()]=h;aliases[oldpath]=dest.relative_to(R).as_posix()
    for oldpath,name in ((OLD/'layout.json','layout.json'),(PREP/'recovery_records/original_failure_and_partials.json','original_partials_manifest.json')):
        with (NEW/name).open('xb') as f:f.write(oldpath.read_bytes())
    receipt=dict(status='SINGLE_SCHEMA_DELIVERY_RECOVERY_READY',recovery_number=1,old_root=OLD.relative_to(R).as_posix(),sources=sources,
        source_identity_aliases=aliases,core_archive_semantic_decodes_during_copy=0,original_partial_capsule_semantic_decodes_during_preparation=0,
        original3344draws_preserved=True,new_independent_draws_by_recovered_producer=0,
        original_owned_core_admissions_consumed=2,producer_conditional_core_admissions_planned=2,
        auditor_baseline_core_admissions_planned=2,total_core_admissions_if_complete=6,
        total_layout_decodes_if_complete=4,partial_output_replay_reads_planned=3344,native_admissions=0)
    with (NEW/'recovery_preparation_receipt.json').open('x',encoding='utf8') as f:json.dump(receipt,f,indent=2)
    bindings={}
    for folder in ('src','tools','tests'):
        for path in (R/folder).rglob('*.py'):
            if any(part in ('.venv','__pycache__') for part in path.parts):continue
            bindings[path.relative_to(R).as_posix()]=sha(path.read_bytes())
    paths=[NEW/'layout.json',NEW/'original_partials_manifest.json',NEW/'recovery_preparation_receipt.json',
        R/'experiments/PROFILE_FACTOR_CROSSOVER_DRAFT.md',R/'experiments/20261121_PROFILE_FACTOR_CROSSOVER_DECISION.md',
        R/'experiments/20261121_PROFILE_FACTOR_PREPARATION2_CONTRACT.md',R/'experiments/20261121_PROFILE_FACTOR_RECORD_DESCRIPTOR_RECOVERY.md',
        PREP/'recovery_records/unchanged_science_receipt.json',PREP/'constructed_sensitivity_trials.json',PREP/'weak_fixture_original_failure.txt',
        OLD/'study/producer_original_failure.json',R/'reports/20261121_PROFILE_FACTOR_PREPARATION1_REPORT.md']
    for path in (PREP/'recovery_records/original_code').rglob('*.py'):paths.append(path)
    for path in paths:bindings[path.relative_to(R).as_posix()]=sha(path.read_bytes())
    spec=dict(id='OWNED_PROFILE_FACTOR_SCHEMA_RECOVERY1',owned=True,status='OWNED_FROZEN',owned_root=NEW.relative_to(R).as_posix(),
        out=(NEW/'study').relative_to(R).as_posix(),layout=(NEW/'layout.json').relative_to(R).as_posix(),
        source_role='OWNED_INVENTED_PROFILE_FACTOR_CROSSOVER',sources=sources,source_order=list(sources),bindings=bindings,
        producer_recovery_number=1,producer_partial_replay_manifest=(NEW/'original_partials_manifest.json').relative_to(R).as_posix(),
        original_root=OLD.relative_to(R).as_posix(),prior_baseline_core_admissions_consumed=2,
        producer_core_admissions_current_attempt='CONDITIONAL_2_OF_2_PRODUCER_RECOVERY1',auditor_core_admissions_current_attempt='BASELINE_2',
        expected_total_owned_core_admissions_if_complete=6,expected_total_layout_decodes_if_complete=4,
        producer_remaining_recoveries=0,auditor_recoveries_available=1,verifier_recoveries_available=1,
        hard_seconds=12000,memory_bytes=768*1024**2,main_bytes=64*1024**2,raw_generation_bytes=128*1024**2,package_bytes=512*1024**2,
        expected_generated_cohorts=3344,expected_selected_replays=176,native_admissions=0,
        original_sampling_attempt_seconds=record['original_sampling_attempt_seconds'],original_sampling_conservative_projection_seconds=record['original_conservative_projection_seconds'])
    with (NEW/'owned_spec.json').open('x',encoding='utf8') as f:json.dump(spec,f,indent=2,sort_keys=True)
    print(json.dumps(dict(status=receipt['status'],spec=(NEW/'owned_spec.json').relative_to(R).as_posix(),bindings=len(bindings),new_native_reads=0)))
if __name__=='__main__':main()
