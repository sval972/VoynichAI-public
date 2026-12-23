from pathlib import Path
from datetime import datetime,timezone
import sys,unittest,io,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz,savegz,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.train_graphic_gap_support import project_row,pair_rows,support_inventory
from tests.test_train_graphic_gap_support import TestTrainGraphicGapSupport
for name in ['preregistration','code_freeze']:verify_bindings(load('data/metadata/E741_'+name+'.json')['bindings'])
out=Path('results/E741/v1');assert not out.exists();out.mkdir(parents=True);start=time.perf_counter();stream=io.StringIO();r=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(TestTrainGraphicGapSupport));dump(out/'scientific_tests.json',dict(all_complete=r.wasSuccessful(),tests=r.testsRun,output=stream.getvalue()));assert r.wasSuccessful()
split=load('data/metadata/folio_split.json');raw=readgz('results/E719/v1/TRAIN_source_rows.jsonl.gz');assert len(raw)==5464
projected=[project_row(row,i,split) for i,row in enumerate(raw)];pairs=pair_rows(projected);result=support_inventory(projected,pairs)
savegz(out/'row_support.jsonl.gz',projected);savegz(out/'locus_pairs.jsonl.gz',pairs);savegz(out/'gap_events.jsonl.gz',result['gap_events']);dump(out/'ordinary_loci_by_page.json',result['ordinary_loci_by_page']);dump(out/'summary.json',result['summary'])
dump(Path('data/metadata/E741_exposure_log.json'),dict(utc=datetime.now(timezone.utc).isoformat(),source='results/E719/v1/TRAIN_source_rows.jsonl.gz',source_sha256=sha('results/E719/v1/TRAIN_source_rows.jsonl.gz'),TRAIN_rows_reused=5464,validation_or_test_body_reads=0,new_physical_or_semantic_annotations=False,existing_tokenization_and_witnesses_unchanged=True,no_effect_metric_computed=True))
assert time.perf_counter()-start<30 and sum(p.stat().st_size for p in out.iterdir())<33554432;print(result['summary'])
