from pathlib import Path
from datetime import datetime,timezone
import sys,gzip,json,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.native_leaf_selection import select_leaf
from tests.test_native_leaf_selection import NativeLeafSelectionTests
p=load('data/metadata/E721_preregistration.json');verify_bindings(p['bindings']);candidate=p['candidate']
suite=unittest.defaultTestLoader.loadTestsFromTestCase(NativeLeafSelectionTests);r=unittest.TextTestRunner(verbosity=2).run(suite);assert r.wasSuccessful()
selection=select_leaf(candidate,load('data/metadata/yale_canvases.json'),load('data/metadata/folio_split.json'))
assert selection['expected_dimensions'][0]*selection['expected_dimensions'][1]<=p['pixel_cap']
with gzip.open('results/E719/v1/TRAIN_source_rows.jsonl.gz','rt',encoding='utf8') as f:rows=[json.loads(line) for line in f]
frozen={s:rows[i] for s,i in candidate['source_indices'].items()};source_positions={}
for s,target in frozen.items():
    assert target['split']=='train' and target['locus_id']==candidate['locus_id']
    same=[r for r in rows if r['source_id']==s and r['page']==candidate['page'] and r['locus_type'] in ('L0','La','Lc','Lf','Ln','Lp','Ls','Lt','Lx','Lz')]
    same.sort(key=lambda r:r['source_line_start']);source_positions[s]=dict(all_nominal_labels=len(same),target_ordinal_one_based=1+[r['locus_id'] for r in same].index(candidate['locus_id']),not_physical_reading_order=True)
out=Path('results/E721/v1');assert not out.exists();out.mkdir(parents=True)
dump(out/'source_selection.json',selection);dump(out/'primed_source_cues.json',dict(utc=datetime.now(timezone.utc).isoformat(),fixtures=r.testsRun,candidate_source_rows=frozen,source_order_cues=source_positions,known_prior_exposure_logs=['data/metadata/E045_visual_exposure.json','data/metadata/E366_TRAIN_exposure.json'],new_observer_not_blind_or_independent=True,transcription_word_meaning=None))
paths=['src/corpus/native_leaf_selection.py','tests/test_native_leaf_selection.py','tools/prepare_E721_source_selection.py','tools/acquire_E721_source_leaf.py','tools/freeze_E721_stages.py',(out/'source_selection.json').as_posix(),(out/'primed_source_cues.json').as_posix(),'data/metadata/E045_visual_exposure.json','data/metadata/E366_TRAIN_exposure.json']
dest=Path('data/metadata/E721_code_freeze.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),before_get_and_visual=True,bindings={path:sha(path) for path in paths}))
print(dict(fixtures=r.testsRun,page=candidate['page'],locus=candidate['locus_id'],dimensions=selection['expected_dimensions'],source_order_cues=source_positions))
