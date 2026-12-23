from pathlib import Path
import sys,itertools,time,unittest,io
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.partial_key_agreement import agreement_extension
for n in ['preregistration','qualification_code_freeze']:verify_bindings(load('data/metadata/E654_'+n+'.json')['bindings'])
out=Path('results/E654/v1/QUALIFICATION');out.mkdir(parents=True,exist_ok=False);stream=io.StringIO();tr=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_partial_key_agreement'));(out/'fixtures.txt').write_text(stream.getvalue(),encoding='utf8');assert tr.wasSuccessful() and tr.testsRun==10
domain=['a','b','aa','ab','ba','bb'];partials=[[[u,v] for u,v in zip(us,vs)] for n in range(3) for us in itertools.combinations([0,1],n) for vs in itertools.permutations(domain,n)];teachers=[[[0,a],[1,b]] for a,b in itertools.permutations(domain,2)];requested=[[],[0],[1],[0,1]];assert len(partials)==43;cases=[];start=time.monotonic()
for p in partials:
    for t in teachers:
        for us in requested:cases.append(dict(partial=p,teacher=t,requested_units=us,result=agreement_extension([0,1],['a','b'],p,t,us)))
assert len(cases)==5160;savegz(out/'cases.jsonl.gz',cases);dump(out/'summary.json',dict(status='COMPLETE_EXECUTION',questions=5160,fixtures=10,seconds=time.monotonic()-start));print(dict(questions=5160))
