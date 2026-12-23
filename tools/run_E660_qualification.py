from pathlib import Path
import sys,itertools,collections,unittest,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.word_power_necessities import word_power,power_eligible,match_word_feature_capacity,collision_allowed_power_coverage
for n in ['preregistration','code_freeze']:verify_bindings(load('data/metadata/E660_'+n+'.json')['bindings'])
out=Path('results/E660/v1/QUALIFICATION');out.mkdir(parents=True,exist_ok=False)
tr=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_word_power_necessities.py'));assert tr.wasSuccessful()
words=[''.join(w) for n in range(1,9) for w in itertools.product('ab',repeat=n)]
powers=[dict(word=w,result=word_power(w)) for w in words];savegz(out/'binary_powers.jsonl.gz',powers)
codes=['a','b','aa','ab','ba','bb'];equations=[]
for w in words:
    wp=word_power(w)
    for a,b in itertools.product(codes,repeat=2):
        key={'a':a,'b':b};raw=''.join(key[c] for c in w);rp=word_power(raw);source=(wp['length'],wp['maximal_exponent']);target=(rp['length'],rp['maximal_exponent'])
        assert power_eligible(target,source,2,'PLAIN_TO_NATIVE') and power_eligible(source,target,2,'NATIVE_TO_PLAIN_ALLOW_COLLISIONS')
        equations.append(dict(word=w,codes=[a,b],raw=raw,result=rp))
savegz(out/'morphism_equations.jsonl.gz',equations)
features=[(1,1),(2,1),(2,2)];multisets=[list(xs) for n in range(5) for xs in itertools.combinations_with_replacement(features,n)];rows=[];start=time.monotonic()
for ts in multisets:
    for ss in multisets:
        for L in [1,2,4]:
            th=dict(collections.Counter(ts));sh=dict(collections.Counter(ss));rows.append(dict(target_features=ts,source_features=ss,L=L,encoder=match_word_feature_capacity(th,sh,L,'PLAIN_TO_NATIVE'),decoder_UD=match_word_feature_capacity(th,sh,L,'NATIVE_TO_PLAIN_WITH_UD'),decoder_collisions=collision_allowed_power_coverage(th,sh,L)))
savegz(out/'feature_cases.jsonl.gz',rows);dump(out/'summary.json',dict(all_complete=True,fixtures=tr.testsRun,binary_words=len(words),morphism_equations=len(equations),matching_questions=len(rows)*2,coverage_questions=len(rows),seconds=time.monotonic()-start));print(dict(words=len(words),morphisms=len(equations),matching=len(rows)*2))

