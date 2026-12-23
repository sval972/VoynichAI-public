"""Assess completed full invented qualification without reopening its inputs."""
from pathlib import Path
import argparse
import hashlib
import json
import time


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--spec',required=True)
    args=parser.parse_args()
    load=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
    spec=load(args.spec);assert spec['owned'] is True
    out=Path(spec['out']);root=Path(spec['owned_root'])
    assert out.resolve().is_relative_to(Path.cwd()/'results/preparation/20261121_internal_template/owned')
    builder=load(root/'builder_complete.json')
    assert builder['status']=='COMPLETE' and builder['native_source_file_admissions']==0
    assert builder['seconds']<2400 and builder['peak_working_set_bytes']<768*1024**2
    producer=load(out/'producer_complete.json');auditor=load(out/'auditor_complete.json')
    verifier=load(out/'independent_verification.json')
    assert producer['status']=='COMPLETE' and auditor['status']=='AUDIT_PASS'
    assert producer['freeze_commit']==auditor['freeze_commit']
    for name,receipt in [('producer',producer),('auditor',auditor)]:
        assert receipt['original_source_file_admissions']==0 and receipt['owned_source_file_admissions']==2
        assert receipt['sources_consumed']==spec['source_order']
        journal=[json.loads(line) for line in (out/(name+'_source_journal.jsonl')).read_text().splitlines()]
        assert [r['path'] for r in journal]==spec['source_order']
        assert {r['path']:r['sha256'] for r in journal}==spec['sources']
        assert all(r['role']==spec['source_role'] for r in journal)
        assert receipt['seconds']<12000 and receipt['peak_working_set_bytes']<768*1024**2
        assert receipt['generated_uncompressed_bytes']<128*1024**2
        generations=[p for p in receipt['outputs'] if '/generation/' in p]
        assert len(generations)==5016
        for path,expected in receipt['outputs'].items():
            assert Path(path).resolve().is_relative_to(out.resolve())
            assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==expected,path
    assert verifier['status']=='PASS' and verifier['original_source_file_admissions']==0
    assert (verifier['fits'],verifier['records'],verifier['forecast_words'],verifier['new_cohorts'],
        verifier['selected_exact_generation_replays'],verifier['owned_reference_text_checks'])==(10,2257,17676,5016,264,1672)
    assert verifier['seconds']<12000 and verifier['peak_working_set_bytes']<768*1024**2
    for path,expected in spec['bindings'].items():
        assert path not in spec['sources']
        assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==expected,path
    package_bytes=sum(p.stat().st_size for p in root.rglob('*') if p.is_file())
    assert package_bytes<512*1024**2
    phases={name:receipt['seconds'] for name,receipt in [('producer',producer),('auditor',auditor),('verifier',verifier)]}
    conservative=1.5*max(phases.values());ready=conservative<=12000
    result=dict(status='FULL_OWNED_QUALIFIED' if ready else 'PARKED_COST_NO_NATIVE',
        full_volume_correctness_pass=True,cost_pass=ready,conservative_seconds=conservative,
        phase_seconds=phases,hard_seconds=12000,package_bytes=package_bytes,
        original_native_source_file_admissions=0,owned_source_file_admissions=4,
        original_startup_failure_preserved=True,technical_corrections_used=1,
        original_input_archives_reopened_by_qualifier=False,
        inherited_native_reference_texts_reopened=False,freeze_commit=producer['freeze_commit'],
        protocol=spec['scientific_protocol'],qualified_unix=time.time())
    path=out/'qualification.json'
    with path.open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.write('\n')
    print(json.dumps(result),flush=True)


if __name__=='__main__':main()
