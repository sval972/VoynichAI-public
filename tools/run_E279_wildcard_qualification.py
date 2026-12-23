from pathlib import Path
from collections import defaultdict
from fractions import Fraction as F
from math import log,exp
import sys,time,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,savegz
from tools.E269_control_spec import encode
from tools.E279_control_spec import UNITS,BOUND,WEIGHTS,PRIOR,originals,paths,expected_observations
from src.statistics.wildcard_abbreviation_channel import LengthOnlyAbbreviationChannel as C,FiniteLexiconInverse
T=time.perf_counter();O=Path('results/E279/v1');reg=load('data/metadata/E279_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not O.exists();O.mkdir(parents=True)
suite=unittest.defaultTestLoader.discover('tests',pattern='test_wildcard_abbreviation_channel.py');result=unittest.TextTestRunner(verbosity=1).run(suite);dump(O/'fixtures.json',dict(tests=result.testsRun,errors=len(result.errors),failures=len(result.failures),pass_=result.wasSuccessful()));assert result.wasSuccessful()
channel=C(UNITS,BOUND);records=[];positive=defaultdict(set);total_paths=0;wordcases=0
for wi,weights in enumerate(WEIGHTS):
    theta=tuple(log(float(w)) for w in weights)
    for word in originals():
        pp=paths(word,weights);total_paths+=len(pp);outputs=defaultdict(F)
        for p in pp:outputs[p['raw']]+=p['mass']
        assert sum(outputs.values(),F())==1;wordcases+=1
        for raw,q in sorted(outputs.items()):
            s=channel.word_statistics(raw,word,theta);assert abs(s['probability']-float(q))<1e-10
            records.append(dict(weight_index=wi,word=word,raw=raw,statistics=encode(s)));positive[raw].add(word)
savegz(O/'word_statistics.jsonl.gz',records)
inverse=FiniteLexiconInverse(originals(),UNITS,BOUND);queries=[]
for raw,words in sorted(positive.items()):
    found,states=inverse.candidates(raw);assert found==tuple(sorted(words));queries.append(dict(raw=raw,candidates=found,visited_states=states))
savegz(O/'inverse_records.jsonl.gz',queries);obs=expected_observations();dump(O/'source_data.json',encode(dict(units=UNITS,max_consumption=BOUND,source_prior=PRIOR,hidden_generation_weights=WEIGHTS[0],observations=[dict(raw=r,count=n) for r,n,p in obs],total_expected_count=1000,no_expansion_strings_supplied=True,no_generation_paths_supplied_to_fit=True)))
fit=channel.fit(obs,60);dump(O/'fit.json',encode(fit));posts=[dict(raw=raw,count=encode(n),**channel.observation_statistics(raw,prior,fit['theta'])) for raw,n,prior in obs];savegz(O/'posteriors.jsonl.gz',encode(posts))
symmetry=[]
for tag,theta in [(str(i),tuple(log(float(x)) for x in w)) for i,w in enumerate(WEIGHTS)]+[('FINAL',fit['theta'])]:
    qq=[channel.word_statistics('x',word,theta)['probability'] for word in ['aa','ab','ba','bb']];assert len(set(qq))==1
    p=channel.observation_statistics('x',PRIOR,theta);symmetry.append(dict(parameters=tag,equal_likelihoods=qq,posterior=p['posterior'],max_posterior=max(p['posterior'].values())))
dump(O/'symmetry_limits.json',symmetry)
trace=fit['trace'];pred=dict(all_probabilities_expected_counts_match_exhaustive=True,all_inverse_sets_match_bruteforce=True,penalized_EM_progress_and_improvement=all(b['penalized_objective']>=a['penalized_objective']-1e-8 for a,b in zip(trace,trace[1:])) and trace[-1]['penalized_objective']>=trace[0]['penalized_objective']+.001,whole_marker_symmetry_and_half_confidence_bound=all(r['max_posterior']<=.5+1e-12 for r in symmetry))
dump(O/'summary.json',dict(word_model_cases=wordcases,probability_expected_count_cases=len(records),enumerated_paths=total_paths,inverse_queries=len(queries),source_observations=len(obs),fixtures=result.testsRun,EM_updates=60,initial_log_likelihood=trace[0]['log_likelihood'],final_log_likelihood=trace[-1]['log_likelihood'],initial_penalized_objective=trace[0]['penalized_objective'],final_penalized_objective=trace[-1]['penalized_objective'],final_parameter_change=fit['parameter_change_at_end'],symmetry_models=3,predictions=pred,joint_descriptive_pass=all(pred.values()),source_free_only=True,known_marker_units_literal_identities_and_finite_lexicon=True,no_expansion_spellings_or_path_labels_in_fit=True,no_native_or_historical_recovery_claim=True,seconds=time.perf_counter()-T));print(load(O/'summary.json'))
