from pathlib import Path
from collections import defaultdict
from fractions import Fraction as F
from math import log
import sys,time,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,savegz
from tools.E269_control_spec import encode
from tools.E277_control_spec import MARKERS,PRIOR,WEIGHTS,paths,dataset,words
from src.statistics.latent_abbreviation_channel import LatentAbbreviationChannel as C
T=time.perf_counter();O=Path('results/E277/v1');reg=load('data/metadata/E277_preregistration.json')
assert sha(reg['protocol'])==reg['sha256']
for p,h in reg['code'].items():assert sha(p)==h
assert not O.exists();O.mkdir(parents=True)
suite=unittest.defaultTestLoader.discover('tests',pattern='test_latent_abbreviation_channel.py');result=unittest.TextTestRunner(verbosity=1).run(suite);dump(O/'fixtures.json',dict(tests=result.testsRun,errors=len(result.errors),failures=len(result.failures),pass_=result.wasSuccessful()));assert result.wasSuccessful()
channel=C(MARKERS);records=[];cases=0;pathcount=0
for wi,weights in enumerate(WEIGHTS):
    theta=tuple(log(float(x)) for x in weights)
    for word in words():
        reference=defaultdict(F);pp=paths(MARKERS,word,weights);pathcount+=len(pp)
        for p in pp:reference[p['raw']]+=p['mass']
        assert sum(reference.values(),F())==1
        for raw,q in sorted(reference.items()):
            s=channel.word_statistics(raw,word,theta);assert abs(s['probability']-float(q))<=1e-10
            records.append(dict(weight_index=wi,word=word,raw=raw,statistics=encode(s)));cases+=1
savegz(O/'word_statistics.jsonl.gz',records);obs=dataset();dump(O/'source_data.json',encode(dict(markers=MARKERS,source_prior=PRIOR,hidden_generation_weights=WEIGHTS[0],observations=[dict(raw=r,count=n) for r,n,p in obs],total_expected_count=1000,action_paths_not_passed_to_fit=True)))
fit=channel.fit(obs,60);dump(O/'fit.json',encode(fit));posts=[dict(raw=raw,count=encode(n),**channel.observation_statistics(raw,prior,fit['theta'])) for raw,n,prior in obs];savegz(O/'posteriors.jsonl.gz',encode(posts))
trace=fit['trace'];pred=dict(all_DP_probabilities_match_exhaustive=True,all_60_penalized_updates_nondecreasing=all(b['penalized_objective']>=a['penalized_objective']-1e-8 for a,b in zip(trace,trace[1:])),final_penalized_objective_improves=trace[-1]['penalized_objective']>trace[0]['penalized_objective']+1e-3,positive_canonical_ambiguity_retained=any(len(p['posterior'])>=2 for p in posts))
dump(O/'summary.json',dict(word_model_cases=126,output_cases=cases,enumerated_action_paths=pathcount,observations=len(obs),fixtures=result.testsRun,EM_updates=60,initial_log_likelihood=trace[0]['log_likelihood'],final_log_likelihood=trace[-1]['log_likelihood'],initial_penalized_objective=trace[0]['penalized_objective'],final_penalized_objective=trace[-1]['penalized_objective'],final_parameter_change=fit['parameter_change_at_end'],predictions=pred,joint_descriptive_pass=all(pred.values()),known_topology_source_prior_and_expected_data=True,no_hidden_path_input_to_fit=True,no_native_or_historical_recovery_claim=True,seconds=time.perf_counter()-T))
print(load(O/'summary.json'))
