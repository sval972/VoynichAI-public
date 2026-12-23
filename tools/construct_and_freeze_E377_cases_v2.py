from pathlib import Path
from datetime import datetime,timezone
import sys,gzip,json,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.research_checkpoint_helpers import registration_commit
from tools.E377_known_lexical_cases import inventories,build_case,omission_runs
reg=load('data/metadata/E377_preregistration.json');verify_bindings(reg['bindings']);amend=load('data/metadata/E377_source_view_amendment.json');verify_bindings(amend['bindings'])
suite=unittest.defaultTestLoader.loadTestsFromNames(['tests.test_E377_known_lexical_cases','tests.test_E376_joint_lexical_constraints']);res=unittest.TextTestRunner().run(suite);assert res.wasSuccessful() and res.testsRun==24
with gzip.open(reg['source_lexicon'],'rt',encoding='utf-8') as f:source=[json.loads(l) for l in f]
source=[r for r in source if r['view'] in reg['views']] # Exact registered header projection; other source views remain in immutable raw archive.
vocabs=inventories(source);R=Path('results/E377/v1');assert not R.exists();R.mkdir(parents=True);dump(R/'fixtures.json',dict(tests=24,failures=0,errors=0));dump(R/'fitting_vocabularies.json',vocabs)
cases=[];truth=[];runs=[]
for view in reg['views']:
    for i in range(reg['sets_per_view']):
        c,t=build_case(view,i,vocabs[view]);cases.append(c);truth.append(t);runs.extend(omission_runs(c,t))
for name,value in [('cipher_cases.json',cases),('source_truth.json',truth),('cipher_runs.json',runs)]:dump(R/name,value)
assert len(cases)==128 and len(runs)==896
paths=[p.as_posix() for p in R.iterdir() if p.is_file()];p=Path('data/metadata/E377_case_freeze.json');assert not p.exists()
dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={f:sha(f) for f in paths},registration_sha256=sha('data/metadata/E377_preregistration.json'),before_any_solving=True,public_deterministic_constructor_not_blind_human_evidence=True,solver_not_given_truth=True))
registration_commit('E377_CASES',paths+[p.as_posix()],'Freeze exact known-language cipher cases, fitting dictionaries and omitted-word controls before solving')
print('E377 exact fitting vocabularies and896runs frozen before solver dispatch')
