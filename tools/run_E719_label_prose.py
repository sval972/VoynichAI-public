from pathlib import Path
from datetime import datetime,timezone
import sys,time,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.train_label_prose import selected_rows,inventory
from tests.test_train_label_prose import TrainLabelProseTests
start=time.perf_counter();reg=load('data/metadata/E719_preregistration.json')
for name in ('preregistration','code_freeze'):verify_bindings(load('data/metadata/E719_'+name+'.json')['bindings'])
out=Path('results/E719/v1');assert not out.exists();out.mkdir(parents=True)
suite=unittest.defaultTestLoader.loadTestsFromTestCase(TrainLabelProseTests);tested=unittest.TextTestRunner(verbosity=2).run(suite);assert tested.wasSuccessful()
split=load('data/metadata/folio_split.json');rows=[]
for source,path in [('ZL','data/raw/transcriptions/ZL3b-n.txt'),('IT','data/raw/transcriptions/IT2a-n.txt')]:
    rows+=selected_rows(Path(path).read_text(encoding='utf-8-sig'),source,sha(path),split)
result=inventory(rows);savegz(out/'TRAIN_source_rows.jsonl.gz',rows)
for name,value in result.items():dump(out/(name+'.json'),value)
assert time.perf_counter()-start<reg['phase_seconds'] and sum(p.stat().st_size for p in out.rglob('*') if p.is_file())<reg['output_byte_cap']
dump(out/'run_receipt.json',dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,fixtures=tested.testsRun,TRAIN_rows=len(rows),protected_page_bodies_parsed=0,network_requests=0,image_views=0,recurrence_measured=False,seconds=time.perf_counter()-start))
print(result['summary'])
