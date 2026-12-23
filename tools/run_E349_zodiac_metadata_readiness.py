from pathlib import Path
import sys,gzip,json,time,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,savegz
from tools.E349_zodiac_metadata_support import qualified_rows,source_support,shared_support
from tools.E282_process_memory import memory

reg=load('data/metadata/E349_preregistration.json')
for p,h in reg['bindings'].items(): assert sha(p)==h,p
O=Path('results/E349/v1'); assert not O.exists(); O.mkdir(parents=True)
suite=unittest.defaultTestLoader.discover('tests',pattern='test_E349_metadata_support.py')
result=unittest.TextTestRunner(verbosity=1).run(suite)
dump(O/'fixtures.json',dict(tests=result.testsRun,failures=len(result.failures),errors=len(result.errors)))
assert result.wasSuccessful() and result.testsRun==8
start=time.perf_counter(); split=load('data/metadata/folio_split.json'); folds=load('data/metadata/E005_development_folds.json')['folds']
with gzip.open('results/E007/v1/metadata_loci.jsonl.gz','rt',encoding='utf-8') as f:
    rows=qualified_rows((json.loads(line) for line in f),split,folds)
sources=sorted(load('data/metadata/E007_annotation_definitions.json')['source_versions']); assert sources==['CD','FG','GC','IT','ZL']
eligibility=load('results/E329/v1/group_eligibility.json'); eligible={r['group'] for r in eligibility if r['eligible_train']}
for r in eligibility: assert r['original_split']==split[r['group']]['split']
shared,summary=shared_support(rows,eligible)
savegz(O/'zodiac_metadata_rows.jsonl.gz',rows)
dump(O/'source_support.json',source_support(rows,sources)); dump(O/'shared_locus_records.json',shared)
summary.update(status='metadata_readiness_complete',gates=dict(G1='PASS',G2='PASS' if summary['G2'] else 'FAIL',G3='PASS' if summary['G3'] else 'FAIL'),E329_eligible_groups_unchanged=sorted(eligible),no_native_text_or_images_read=True,no_word_meanings_or_anchor=True,exposed_development_metadata=True,seconds=time.perf_counter()-start,memory=memory())
dump(O/'summary.json',summary); print({k:summary[k] for k in ('gates','original_TRAIN_shared_L_groups','E329_eligible_shared_L_groups')})
