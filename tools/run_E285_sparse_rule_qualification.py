from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict
from math import log
import sys,time,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,savegz
from tools.E269_control_spec import encode
from tools.E285_control_spec import CASES,WORDS,PRIOR,FIT_PRIOR
from tools.E285_independent_reference import enumerate_paths
from src.statistics.sparse_spelling_rule_channel import SparseSpellingRuleChannel,SparseRuleDecoder
T=time.perf_counter();O=Path('results/E285/v1');reg=load('data/metadata/E285_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not O.exists();O.mkdir(parents=True)
suite=unittest.defaultTestLoader.discover('tests',pattern='test_sparse_spelling_rule_channel.py');f=unittest.TextTestRunner(verbosity=1).run(suite);dump(O/'fixtures.json',dict(tests=f.testsRun,errors=len(f.errors),failures=len(f.failures),pass_=f.wasSuccessful()));assert f.wasSuccessful() and f.testsRun==31
wordrows=[];observations=[];groups=[];pathcount=0
for ci,case in enumerate(CASES):
    channel=SparseSpellingRuleChannel(case['units'],2,case['rules'],case['background']);theta=[log(float(w)) for w in case['weights']];outputs=set()
    for word in WORDS:
        references,n=enumerate_paths(word,case['units'],2,case['rules'],case['background'],case['weights']);pathcount+=n
        for raw in sorted(references):
            if time.perf_counter()-T>600:raise RuntimeError('registered ten-minute qualification cap')
            stats=channel.word_statistics(raw,word,theta);wordrows.append(encode(dict(case=ci,word=word,raw=raw,statistics=stats)));outputs.add(raw)
    decoder=SparseRuleDecoder(PRIOR,case['units'],2,case['rules'],case['background']);total=0.
    for raw in sorted(outputs):
        stats=decoder.observation_statistics(raw,theta);total+=stats['evidence'];observations.append(encode(dict(case=ci,raw=raw,statistics=stats)))
    groups.append(dict(case=ci,observations=len(outputs),total_evidence=total,word_models=31,signature_groups=sum(len(g['groups']) for g in decoder.groups.values())))
    savegz(O/'word_statistics_progress.jsonl.gz',wordrows);savegz(O/'observation_statistics_progress.jsonl.gz',observations);dump(O/'groups_progress.json',groups);print(groups[-1],flush=True)
savegz(O/'word_statistics.jsonl.gz',wordrows);savegz(O/'observation_statistics.jsonl.gz',observations);dump(O/'groups.json',groups)
counts=defaultdict(F);case=CASES[0]
for word,p in FIT_PRIOR:
    for raw,(q,c,r,b) in enumerate_paths(word,case['units'],2,case['rules'],case['background'],case['weights'])[0].items():counts[raw]+=1000*p*q
data=sorted(counts.items());dump(O/'fit_data.json',encode(dict(prior=FIT_PRIOR,observations=data,exact_expected_counts=True,no_occurrence_answers_or_paths=True)))
class CheckpointDecoder(SparseRuleDecoder):
    calls=0
    def expectation(self,observations,theta):
        if time.perf_counter()-T>600:raise RuntimeError('registered ten-minute qualification cap')
        stats=super().expectation(observations,theta);self.calls+=1
        if self.calls%5==0:dump(O/'fit_progress.json',dict(expectation_calls=self.calls,theta=theta,log_likelihood=stats['log_likelihood'],seconds=time.perf_counter()-T))
        return stats
fit=CheckpointDecoder(FIT_PRIOR,case['units'],2,case['rules'],case['background']).fit(data,60);dump(O/'fit.json',encode(fit))
pred=dict(exhaustive_probability_moment_posterior_agreement_pending=True,grouped_word_statistics_preserved_pending=True,penalized_progress_and_improvement=all(b['penalized_objective']>=a['penalized_objective']-1e-8 for a,b in zip(fit['trace'],fit['trace'][1:])) and fit['trace'][-1]['penalized_objective']>=fit['trace'][0]['penalized_objective']+.001)
dump(O/'summary.json',dict(word_models=124,word_output_cases=len(wordrows),observation_cases=len(observations),independent_reference_paths=pathcount,fixtures=31,EM_updates=60,groups=groups,initial_log_likelihood=fit['trace'][0]['log_likelihood'],final_log_likelihood=fit['trace'][-1]['log_likelihood'],final_parameter_change=fit['parameter_change_at_end'],producer_predictions=pred,independent_agreement_requires_audit=True,source_free_only_no_historical_or_native_claim=True,seconds=time.perf_counter()-T));print(dict(status='producer complete',word_cases=len(wordrows),observations=len(observations)))
