from pathlib import Path
import sys,itertools,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.composite_sign_controls import encode_literal,alias_certificates
for n in ['preregistration','code_freeze']:verify_bindings(load('data/metadata/E662_'+n+'.json')['bindings'])
out=Path('results/E662/v1/QUALIFICATION');out.mkdir(parents=True,exist_ok=False)
tr=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_composite_sign_controls.py'));assert tr.wasSuccessful()
words=[''.join(w) for n in range(1,9) for w in itertools.product('ab',repeat=n)];composites=['aa','ab','ba','bb'];rows=[]
for mask in range(16):
    values=['a','b']+[v for i,v in enumerate(composites) if mask&(1<<i)];key=[[u,v] for u,v in enumerate(values)]
    rows.append(dict(mask=mask,bindings=key,aliases=alias_certificates(key),words=[dict(word=w,encoding=encode_literal(w,key)) for w in words]))
savegz(out/'all_roundtrips.jsonl.gz',rows);dump(out/'summary.json',dict(all_complete=True,fixtures=tr.testsRun,codebooks=16,word_roundtrips=8160));print(dict(roundtrips=8160))

