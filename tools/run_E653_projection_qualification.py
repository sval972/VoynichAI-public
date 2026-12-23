from pathlib import Path
import sys,random,time,unittest,io,unicodedata
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.source_view_projection import project_ar_letters
for n in ['preregistration','qualification_code_freeze']:verify_bindings(load('data/metadata/E653_'+n+'.json')['bindings'])
out=Path('results/E653/v1/QUALIFICATION');out.mkdir(parents=True,exist_ok=False);stream=io.StringIO();tr=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_source_view_projection'));(out/'fixtures.txt').write_text(stream.getvalue(),encoding='utf8');assert tr.wasSuccessful() and tr.testsRun==10
rng=random.Random(653);pool=list('ابتثجحخأإآاةىؤئءًَّٰـ')+list('aאבα')+['\u200c','\u200d','\u0301','/',' ','\n','\U0001ee00'];cases=[];start=time.monotonic()
for i in range(1000):
    surface=''.join(rng.choice(pool) for j in range(rng.randint(0,24)));offset=rng.randint(0,100000);cases.append(dict(case_id=f'Q{i:04}',surface=surface,start_byte=offset,result=project_ar_letters(surface,offset)))
savegz(out/'cases.jsonl.gz',cases);dump(out/'summary.json',dict(status='COMPLETE_EXECUTION',cases=1000,fixtures=10,seed=653,unicode_version=unicodedata.unidata_version,seconds=time.monotonic()-start));print(dict(cases=1000))
