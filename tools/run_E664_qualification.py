from pathlib import Path
import sys,itertools,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.forced_dictionary_extension import extend_dictionary
for n in ['preregistration','qualification_code_freeze']:verify_bindings(load('data/metadata/E664_'+n+'.json')['bindings'])
out=Path('results/E664/v1/QUALIFICATION');out.mkdir(parents=True,exist_ok=False)
tr=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_forced_dictionary_extension.py'));assert tr.wasSuccessful()
domain=['a','b','aa','ab','ba','bb'];partials=[[]]+[[[u,c]] for u in [0,1] for c in domain]+[[[0,a],[1,b]] for a,b in itertools.permutations(domain,2)]
constraints=[[0],[1],[0,1],[0,0]];rows=[]
for pi,seed in enumerate(partials):
    for dm in range(64):
        dictionary=[w for i,w in enumerate(domain) if dm&(1<<i)]
        for wm in range(16):
            words=[w for i,w in enumerate(constraints) if wm&(1<<i)]
            r=extend_dictionary(words,dictionary,[0,1],['a','b'],2,seed,max_checks=1000000,max_word_steps=10000,max_rounds=64)
            rows.append(dict(case_id=f'Q{len(rows):05}',partial_index=pi,dictionary_mask=dm,word_mask=wm,seed=seed,dictionary=dictionary,words=words,result=r))
assert len(rows)==44032;savegz(out/'all_cases.jsonl.gz',rows);dump(out/'summary.json',dict(all_complete=True,fixtures=tr.testsRun,cases=len(rows)));print(dict(cases=len(rows)))

