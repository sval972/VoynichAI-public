from pathlib import Path
import sys,itertools,collections,unittest,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.directional_length_necessities import match_directional_capacity,collision_allowed_coverage
for n in ['preregistration','code_freeze']:verify_bindings(load('data/metadata/E659_'+n+'.json')['bindings'])
out=Path('results/E659/v1/QUALIFICATION');out.mkdir(parents=True,exist_ok=False)
tr=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_directional_length_necessities.py'));assert tr.wasSuccessful()
multisets=[list(v) for n in range(5) for v in itertools.combinations_with_replacement([1,2,3],n)];rows=[];start=time.monotonic()
for target in multisets:
    for source in multisets:
        for L in [1,2,4]:
            th=dict(collections.Counter(target));sh=dict(collections.Counter(source))
            rows.append(dict(target_lengths=target,source_lengths=source,L=L,encoder=match_directional_capacity(th,sh,L,'PLAIN_TO_NATIVE'),decoder_UD=match_directional_capacity(th,sh,L,'NATIVE_TO_PLAIN_WITH_UD'),decoder_collisions=collision_allowed_coverage(th,sh,L)))
savegz(out/'cases.jsonl.gz',rows);dump(out/'summary.json',dict(all_complete=True,fixtures=tr.testsRun,matching_questions=2*len(rows),coverage_questions=len(rows),seconds=time.monotonic()-start));print(dict(cases=len(rows)))

