from pathlib import Path
from datetime import datetime,timezone
from itertools import product
import sys,time,unittest,io
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E727_fixed_systems import systems
from src.statistics.lexical_junction import System,inverse,apply_analysis
from tests.test_lexical_junction import TestLexicalJunction

r=Path('results/E727/v1');assert not r.exists();r.mkdir(parents=True)
reg=load('data/metadata/E727_preregistration.json');verify_bindings(reg['bindings']);verify_bindings(load('data/metadata/E727_code_freeze.json')['bindings'])
models=systems();dump(r/'systems.json',[s.to_dict() for s in models])
dump(Path('data/metadata/E727_systems_before_qualification.json'),dict(utc=datetime.now(timezone.utc).isoformat(),path=(r/'systems.json').as_posix(),sha256=sha(r/'systems.json'),before_unit_tests_and_queries=True))
start=time.perf_counter();stream=io.StringIO();suite=unittest.defaultTestLoader.loadTestsFromTestCase(TestLexicalJunction)
test=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite)
dump(r/'scientific_tests.json',dict(tests_run=test.testsRun,failures=len(test.failures),errors=len(test.errors),all_complete=test.wasSuccessful(),output=stream.getvalue()))
assert test.wasSuccessful(),stream.getvalue()
rows=[]
for m,s in enumerate(models):
    for n in range(5):
        for y in product((0,1),repeat=n):
            assert time.perf_counter()-start<600
            answer=inverse(s,y)
            assert answer['status']=='EXACT'
            for w in answer['witnesses']:
                output,emits=apply_analysis(s,w['words'],w['rules']);assert output==y and [list(e) for e in emits]==w['emissions']
            rows.append(dict(system=m,surface=list(y),**answer))
savegz(r/'small_grid.jsonl.gz',rows)
large=inverse(System((0,),[(0,),(0,0)]),(0,)*100,witness_cap=3)
dump(r/'large_ambiguity.json',dict(surface_length=100,lexicon=[[0],[0,0]],**large))
censors=[dict(query='STATE_CAP_1',**inverse(models[0],(0,),max_states=1)),dict(query='EDGE_CAP_0',**inverse(models[0],(0,),max_edges=0)),dict(query='STATE_CAP_0',**inverse(models[0],(0,),max_states=0))]
dump(r/'censors.json',censors)
summary=dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,fixtures=test.testsRun,systems=6,small_queries=len(rows),small_analyses=sum(int(a['count']) for a in rows),small_witnesses=sum(len(a['witnesses']) for a in rows),ambiguous_queries=sum(int(a['count'])>1 for a in rows),no_solution_queries=sum(int(a['count'])==0 for a in rows),large_count=large['count'],large_witnesses=len(large['witnesses']),large_witnesses_truncated=large['witnesses_truncated'],censored_queries=len(censors),natural_or_native_queries=0,seconds=time.perf_counter()-start)
dump(r/'summary.json',summary)
assert sum(p.stat().st_size for p in r.rglob('*') if p.is_file())<67108864
print(summary)
