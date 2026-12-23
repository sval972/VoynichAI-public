from pathlib import Path
from datetime import datetime,timezone
import sys,time,hashlib,json,unittest
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
reg=load('data/metadata/E383_preregistration.json');verify_bindings(reg['bindings']);plan=load(reg['plan']);verify_bindings(plan['source_manifest_bindings'])
t=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromName('tests.test_E383_archive_descriptors'));assert t.wasSuccessful() and t.testsRun==4
R=Path('results/E383/v1');assert not R.exists();R.mkdir(parents=True)
dump(R/'fixtures.json',dict(tests=4,errors=0,failures=0))
start=time.perf_counter();done=0;bytes_read=0;failure=None;capped=False
dump(R/'started.json',dict(started_utc=datetime.now(timezone.utc).isoformat(),files=reg['expected_artifacts'],manifests=reg['source_manifests'],seconds_cap=reg['seconds_cap'],scope='Declared immutable artifacts only; protected content opaque byte checksums'))
with (R/'all_hash_checks.jsonl').open('x',encoding='utf8',newline='\n') as log:
    for p,h in plan['expected_artifacts'].items():
        if time.perf_counter()-start>=reg['seconds_cap']:capped=True;break
        path=Path(p)
        if not path.is_file():failure=dict(path=p,reason='missing');log.write(json.dumps(failure)+'\n');log.flush();break
        hasher=hashlib.sha256();n=0
        with path.open('rb') as f:
            while b:=f.read(2**20):hasher.update(b);n+=len(b)
        actual=hasher.hexdigest();result=dict(path=p,expected=h,actual=actual,bytes=n,match=actual==h)
        log.write(json.dumps(result,separators=(',',':'))+'\n');done+=1;bytes_read+=n
        if actual!=h:failure=result;log.flush();break
        if done%reg['checkpoint_every_files']==0:
            log.flush();dump(R/'checkpoint.json',dict(files_checked=done,bytes_read=bytes_read,last=p,seconds=time.perf_counter()-start))
status='FAIL' if failure else 'INCOMPLETE' if capped else 'PASS'
dump(R/'validation.json',dict(status=status,files_checked=done,bytes_read=bytes_read,expected_artifacts=reg['expected_artifacts'],source_manifests=reg['source_manifests'],failure=failure,capped=capped,scientific_fixtures=4,protected_content_checksum_only=True,source_fixture_version_gap_not_repaired=True,no_external_replication_claim=True,seconds=time.perf_counter()-start))
assert sum(p.stat().st_size for p in R.iterdir() if p.is_file())<reg['artifact_cap_bytes']
print(load(R/'validation.json'))
