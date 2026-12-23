from pathlib import Path
from math import log
from collections import defaultdict
from fractions import Fraction as F
import sys,time,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,savegz
from tools.E269_control_spec import encode
from tools.E281_control_spec import CASES,WEIGHTS,WORDS,PRIOR,FIT_PRIOR,outputs
from src.statistics.shared_lexicon_wildcard import SharedLexiconWildcard
T=time.perf_counter();O=Path('results/E281/v1');reg=load('data/metadata/E281_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not O.exists();O.mkdir(parents=True)
suite=unittest.defaultTestLoader.discover('tests',pattern='test_shared_lexicon_wildcard.py');f=unittest.TextTestRunner(verbosity=1).run(suite);dump(O/'fixtures.json',dict(tests=f.testsRun,errors=len(f.errors),failures=len(f.failures),pass_=f.wasSuccessful()));assert f.wasSuccessful() and f.testsRun==25
rows=[];groups=[]
for ci,units in enumerate(CASES):
    queries=sorted({raw for w,p in PRIOR for raw in outputs(w,units,WEIGHTS[0])})
    graph=SharedLexiconWildcard(PRIOR,units,2)
    for wi,weights in enumerate(WEIGHTS):
        theta=[log(float(w)) for w in weights];total=0.;start=time.perf_counter()
        for raw in queries:
            if time.perf_counter()-T>600:raise RuntimeError('registered 10-minute qualification cap')
            s=graph.observation_statistics(raw,None,theta);total+=s['evidence'];rows.append(encode(dict(case=ci,weight_index=wi,raw=raw,statistics=s)))
        groups.append(dict(case=ci,weight_index=wi,queries=len(queries),sum_evidence=total,graph_states=sum(len(g['states']) for g in graph.graphs.values()),graph_edges=sum(len(g['edges']) for g in graph.graphs.values()),seconds=time.perf_counter()-start))
        savegz(O/'observation_statistics_progress.jsonl.gz',rows);dump(O/'groups_progress.json',groups);print(groups[-1],flush=True)
savegz(O/'observation_statistics.jsonl.gz',rows);dump(O/'groups.json',groups)
counts=defaultdict(F)
for word,p in FIT_PRIOR:
    for raw,q in outputs(word,CASES[0],WEIGHTS[0]).items():counts[raw]+=1000*p*q
data=sorted(counts.items());dump(O/'fit_data.json',encode(dict(prior=FIT_PRIOR,observations=data,exact_expected_counts=True,no_paths_expansion_spellings_or_paired_answers=True)))
class CheckpointGraph(SharedLexiconWildcard):
    calls=0
    def expectation(self,observations,theta):
        if time.perf_counter()-T>600:raise RuntimeError('registered 10-minute qualification cap')
        s=super().expectation(observations,theta);self.calls+=1
        if (self.calls-1)%5==0:dump(O/'fit_progress.json',dict(expectation_calls=self.calls,theta=list(theta),log_likelihood=s['log_likelihood'],seconds=time.perf_counter()-T))
        return s
fit=CheckpointGraph(FIT_PRIOR,CASES[0],2).fit(data,iterations=60);dump(O/'fit.json',encode(fit))
pred=dict(independent_exhaustive_agreement_pending=True,all_six_total_evidences_normalized=all(abs(g['sum_evidence']-1)<1e-10 for g in groups),penalized_progress_and_improvement=all(b['penalized_objective']>=a['penalized_objective']-1e-8 for a,b in zip(fit['trace'],fit['trace'][1:])) and fit['trace'][-1]['penalized_objective']>=fit['trace'][0]['penalized_objective']+.001)
dump(O/'summary.json',dict(observations=len(rows),groups=groups,fixtures=f.testsRun,EM_updates=60,initial_log_likelihood=fit['trace'][0]['log_likelihood'],final_log_likelihood=fit['trace'][-1]['log_likelihood'],final_parameter_change=fit['parameter_change_at_end'],producer_predictions=pred,independent_agreement_requires_audit=True,no_historical_native_or_recovery_claim=True,seconds=time.perf_counter()-T));print(dict(status='producer complete',rows=len(rows)))
