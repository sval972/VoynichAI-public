from pathlib import Path
import sys,time,gzip,json,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E669_inventory_tables import Inventory
from src.corpus.local_evidence_v2 import describe_local
for n in ['preregistration','code_freeze','provenance_freeze','amendment_v2','code_v2_freeze']:verify_bindings(load('data/metadata/E669_'+n+'.json')['bindings'])
check_guard('E669_INDEPENDENT_PROVENANCE_AUDIT');out=Path('results/E669/v2/DESCRIPTORS');out.mkdir(parents=True,exist_ok=False)
suite=unittest.defaultTestLoader.discover('tests',pattern='test_local_evidence_v2.py');assert suite.countTestCases()==15
tr=unittest.TextTestRunner(verbosity=2).run(suite);assert tr.wasSuccessful();dump(out/'fixtures.json',dict(passed=True,tests=tr.testsRun))
table=Inventory();n=0;start=time.monotonic();p=load('data/metadata/E669_preregistration.json');complete=True
with (out/'all_train_descriptors.jsonl.gz').open('xb') as raw,gzip.GzipFile(fileobj=raw,mode='wb',mtime=0) as stream:
    for i,e in enumerate(read('results/E669/v1/PROVENANCE/all_train_origins.jsonl.gz')):
        if Path(p['stop_marker']).exists() or time.monotonic()-start>p['phase_seconds']:complete=False;break
        r=e['source_record'];d=describe_local(r,e['origin_ledger'],e['descriptors']['old_strict_eligible']);table.add(r,e['origin_ledger'],d)
        record=dict(v1_record_index=i,source_id=r['source_id'],locus_id=r['locus_id'],descriptors=d)
        stream.write((json.dumps(record,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf8'));n+=1
dump(out/'summary.json',dict(status='COMPLETE' if complete else 'CENSORED',records=n,tables=table.value(),seconds=time.monotonic()-start,original_ledgers_linked_not_rewritten=True));print(dict(records=n,seconds=time.monotonic()-start))
