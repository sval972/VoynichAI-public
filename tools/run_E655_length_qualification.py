from pathlib import Path
import sys,itertools,collections,time,unittest,io
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.length_capacity_matching import match_length_capacity
for n in ['preregistration','qualification_code_freeze']:verify_bindings(load('data/metadata/E655_'+n+'.json')['bindings'])
out=Path('results/E655/v1/QUALIFICATION');out.mkdir(parents=True,exist_ok=False);stream=io.StringIO();tr=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_length_capacity_matching'));(out/'fixtures.txt').write_text(stream.getvalue(),encoding='utf8');assert tr.wasSuccessful() and tr.testsRun==12
multisets=[list(v) for n in range(5) for v in itertools.combinations_with_replacement([1,2,3],n)];assert len(multisets)==35;cases=[];start=time.monotonic()
for target in multisets:
    for source in multisets:
        for L in [1,2,4]:cases.append(dict(target_lengths=target,source_lengths=source,max_expansion=L,result=match_length_capacity(dict(collections.Counter(target)),dict(collections.Counter(source)),L)))
assert len(cases)==3675;savegz(out/'cases.jsonl.gz',cases);dump(out/'summary.json',dict(status='COMPLETE_EXECUTION',questions=3675,fixtures=12,seconds=time.monotonic()-start));print(dict(questions=3675))
