from pathlib import Path
from math import log
from itertools import product
import sys,time,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,savegz
from tools.E281_control_spec import CASES,WEIGHTS
from tools.E284_independent_reference import enumerate_expansion_paths
from src.statistics.latent_expansion_counts import ExpansionCounter
T=time.perf_counter();O=Path('results/E284/v1');reg=load('data/metadata/E284_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not O.exists();O.mkdir(parents=True)
suite=unittest.defaultTestLoader.discover('tests',pattern='test_latent_expansion_counts.py');f=unittest.TextTestRunner(verbosity=1).run(suite);dump(O/'fixtures.json',dict(tests=f.testsRun,errors=len(f.errors),failures=len(f.failures),pass_=f.wasSuccessful()));assert f.wasSuccessful() and f.testsRun==12
rows=[];paths=0;words=sorted(''.join(x) for n in range(5) for x in product('ab',repeat=n))
for ci,units in enumerate(CASES):
    for wi,weights in enumerate(WEIGHTS):
        counter=ExpansionCounter(units,2,[log(float(w)) for w in weights])
        for word in words:
            references,n=enumerate_expansion_paths(word,units,weights);paths+=n
            for raw,(q,counts) in sorted(references.items()):
                actual=counter.statistics(raw,word);assert abs(actual['probability']-float(q))<1e-10
                expected={key:float(mass/q) for key,mass in counts.items()}
                assert set(actual['spelling_counts'])==set(expected) and all(abs(actual['spelling_counts'][key]-n)<1e-10 for key,n in expected.items())
                rows.append(dict(case=ci,weight_index=wi,word=word,raw=raw,probability=actual['probability'],spelling_counts=[dict(unit=u,spelling=s,expected=n) for (u,s),n in sorted(actual['spelling_counts'].items())]))
savegz(O/'scientific_qualification.jsonl.gz',rows)
dump(O/'qualification_validation.json',dict(status='pass',word_output_cases=len(rows),exhaustive_paths=paths,fixtures=12,reference_sha256=sha('tools/E284_independent_reference.py'),qualified_before_historical_extraction=True,seconds=time.perf_counter()-T))
print(dict(status='qualified',cases=len(rows),paths=paths))
