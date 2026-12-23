from pathlib import Path
import sys,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
reg=load('data/metadata/E383_preregistration.json');verify_bindings(reg['bindings']);plan=load(reg['plan']);verify_bindings(plan['source_manifest_bindings']);check_guard('E383_archive_integrity_v1')
v=load('results/E383/v1/validation.json');assert v['status']=='PASS' and v['files_checked']==v['expected_artifacts']==42797 and v['source_manifests']==419 and v['bytes_read']==6581155000 and not v['failure'] and not v['capped']
assert v['protected_content_checksum_only'] and v['source_fixture_version_gap_not_repaired']
expected=iter(plan['expected_artifacts'].items());n=0;total=0
with Path('results/E383/v1/all_hash_checks.jsonl').open(encoding='utf8') as f:
    for line in f:
        r=json.loads(line);p,h=next(expected);assert r['path']==p and r['expected']==r['actual']==h and r['match'];n+=1;total+=r['bytes']
assert next(expected,None) is None and n==42797 and total==6581155000
report='reports/E383_FULL_ARCHIVE_INTEGRITY_REPORT.md';assert all('**'+x+'.**' in Path(report).read_text(encoding='utf8') for x in ('Question','Approach','Findings','Limitations','Next step'))
dump(Path('results/E383/retention_validation.json'),dict(status='pass',all_path_hash_record_order_and_byte_totals_replayed=True,fresh_global_scan_is_separate_registered_worker=True,sealer_does_not_repeat_global_scan=True,fixture_source_gap_preserved=True))
bindings=dict(reg['bindings']);bindings['data/metadata/E383_preregistration.json']=sha('data/metadata/E383_preregistration.json')
note='E383 fresh declaredarchive integrity:I1–I3PASS. All42797unique files/419prior manifests/6581155000bytes exact hashes,4fixtures/no mismatch/cap/guardfault,72.429s. Protected content opaquechecksums only; E355original fixtureversion gap remains, not scientific/external replication. Next auditable internal paper v0.7 then continued registered research.'
print(dict(status='sealed',paths=seal('E383',report,note,['tests/test_E383_archive_descriptors.py'],'Dated fresh defined-scope global archive byte audit; no scientific or historical truth inference',bindings)))
