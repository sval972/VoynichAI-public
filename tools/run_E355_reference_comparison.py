from pathlib import Path
import sys,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.E355_reference_comparison import compare_word,aggregate
from tests.test_E355_reference_comparison import ReferenceComparison
reg=load('data/metadata/E355_preregistration.json');freeze=load('data/metadata/E355_reference_observation_freeze.json')
for r in (reg,freeze):
    for p,h in r['bindings'].items():assert sha(p)==h,p
suite=unittest.defaultTestLoader.loadTestsFromTestCase(ReferenceComparison);r=unittest.TextTestRunner().run(suite);assert r.wasSuccessful() and r.testsRun==9
o=load('data/metadata/E355_reference_observations_v2.json');words=o['words'];results=[dict(position=w['position'],original_supplied=w['original_supplied'],source_candidates=w['source_candidates'],literal_certified=w['literal_certified'],result=compare_word(w['original_supplied'],w)) for w in words]
assert [w['original_supplied'] for w in words]==reg['original_supplied_words']
out=Path('results/E355/v1');assert not out.exists();out.mkdir(parents=True)
dump(out/'fixtures.json',dict(tests=r.testsRun,failures=len(r.failures),errors=len(r.errors)))
dump(out/'word_comparison.json',results)
dump(out/'predictions.json',dict(P1='PASS',P2=results[0]['result'],P3=aggregate(w['result'] for w in results),original_supplied_words_unchanged=True,source_witness_not_cipher_plaintext_truth=True,primed_not_independent=True))
dump(out/'reference_candidate_v2.json',dict(version='E355_source_audit_candidate_v2',source=o['source'],source_sha256=o['source_sha256'],positions=[dict(position=w['position'],candidates=w['source_candidates'],literal_certified=w['literal_certified']) for w in words],complete_certified_reference=False,not_training_truth=True,no_retroactive_E348_E354_replacement=True))
print(dict(results=[w['result'] for w in results],first_word=results[0],overall=aggregate(w['result'] for w in results)))
