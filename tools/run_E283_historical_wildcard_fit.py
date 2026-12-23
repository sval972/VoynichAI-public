from pathlib import Path
from fractions import Fraction as F
from math import log2
import sys,time,gc,unittest,numpy as np
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from tools.E269_control_spec import encode
from tools.E283_control_spec import decision,summarize
from tools.E282_process_memory import memory
from src.statistics.shared_lexicon_wildcard import SharedLexiconWildcard
from src.statistics.latent_abbreviation_channel import LatentSupportError
T=time.perf_counter();O=Path('results/E283/v1');reg=load('data/metadata/E283_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not O.exists();O.mkdir(parents=True)
suite=unittest.TestSuite([unittest.defaultTestLoader.discover('tests',pattern='test_shared_lexicon_wildcard.py'),unittest.defaultTestLoader.discover('tests',pattern='test_E283_density_and_ties.py')]);f=unittest.TextTestRunner(verbosity=1).run(suite);dump(O/'fixtures.json',dict(tests=f.testsRun,errors=len(f.errors),failures=len(f.failures),pass_=f.wasSuccessful()));assert f.wasSuccessful() and f.testsRun==33
lexicons=readgz('results/E280/v1/fold_lexicons.jsonl.gz');training=readgz('results/E280/v1/candidate_rows.jsonl.gz');fits=[]
def prior(lex):return [(r['word'],F(2*r['count']+1,lex['lexical_denominator'])) for r in lex['word_counts']]
class CheckpointGraph(SharedLexiconWildcard):
    def __init__(self,lex,fold):super().__init__(prior(lex),lex['marker_units'],8,300000,3000000);self.fold=fold;self.calls=0
    def expectation(self,observations,theta):
        if time.perf_counter()-T>1800:raise RuntimeError('registered thirty-minute producer phase cap')
        s=super().expectation(observations,theta);self.calls+=1
        if self.calls%5==0:
            p=dict(fold=self.fold,expectation_calls=self.calls,theta=list(theta),log_likelihood=s['log_likelihood'],penalized_objective=s['penalized_objective'],seconds=time.perf_counter()-T,memory=memory());dump(O/f'fold_{self.fold}_checkpoint.json',p);print({k:v for k,v in p.items() if k not in ['theta','memory']},flush=True)
        return s
try:
    for lex in lexicons:
        fold=lex['fold'];observations=[(r['surface'],r['count']) for r in training if r['fold']==fold]
        graph=CheckpointGraph(lex,fold);fit=graph.fit(observations,60)
        fits.append(encode(dict(fold=fold,selected_occurrences=sum(n for raw,n in observations),unique_observations=len(observations),markers=graph.markers,fit=fit,evaluation_weights_binary64=np.exp(np.asarray(fit['theta'])).tolist(),literal_weight=1,ridge=1,memory=memory())));savegz(O/'fitted_models_progress.jsonl.gz',fits);del graph,fit;gc.collect();print(dict(fold_complete=fold,seconds=time.perf_counter()-T),flush=True)
except Exception as e:dump(O/'incomplete.json',dict(phase='FIT',reason=repr(e),completed_folds=len(fits),gates_not_scored=True,seconds=time.perf_counter()-T));raise
savegz(O/'fitted_models.jsonl.gz',fits);dump(O/'fit_completed_before_target_queries.json',dict(folds=5,seconds=time.perf_counter()-T,no_target_observations_read_before_fit=True))
# Only fold/raw/index metadata is passed into inverse scoring; old candidates ignored.
oldobs=readgz('results/E272/v1/observation_vectors.jsonl.gz');queries=[dict(observation_index=o['observation_index'],fold=o['fold'],surface=o['surface']) for o in oldobs];del oldobs
dump(O/'evaluation_queries.json',queries);vectors=[];cache={}
try:
    for lex,fit in zip(lexicons,fits):
        fold=lex['fold'];graph=SharedLexiconWildcard(prior(lex),lex['marker_units'],8,300000,3000000)
        for query in [q for q in queries if q['fold']==fold]:
            if time.perf_counter()-T>1800:raise RuntimeError('registered thirty-minute producer phase cap')
            analyses={}
            for label,theta in [('UNIFORM',[0.]*len(graph.markers)),('LATENT',fit['fit']['theta'])]:
                try:stats=graph.observation_statistics(query['surface'],None,theta)
                except LatentSupportError:
                    g=graph.compile(query['surface']);assert len(g['terminal_states'])==0
                    stats=dict(evidence=0.,posterior={},mask_counts={},chosen=[0.]*len(graph.markers),conditional_probabilities={},root_backward_evidence=0.,states=len(g['states']),edges=len(g['edges']))
                analyses[label]=dict(**decision(stats),statistics=stats)
            vector=dict(**query,status='COMPLETE',analyses=analyses);vectors.append(vector);cache[query['observation_index']]=vector
            if len(vectors)%25==0:savegz(O/'observation_progress.jsonl.gz',vectors);print(dict(evaluation_queries=len(vectors),seconds=time.perf_counter()-T),flush=True)
        del graph;gc.collect()
except Exception as e:savegz(O/'incomplete_observations.jsonl.gz',vectors);dump(O/'incomplete.json',dict(phase='EVALUATION',reason=repr(e),observations=len(vectors),gates_not_scored=True,seconds=time.perf_counter()-T));raise
assert len(vectors)==427;savegz(O/'observation_vectors.jsonl.gz',vectors)
# Answer fields enter only assessment after all probability vectors are saved.
oldcases=readgz('results/E272/v1/case_records.jsonl.gz');cases=[]
for old in oldcases:
    reference=old['original_reference'];truth=reference['dipl'];rawprob=F(*old['analyses']['OPPORTUNITY_POSITION/LEX90_M2_10']['comparison']['RAW_probability']);answers={}
    for label,a in cache[old['observation_index']]['analyses'].items():
        posterior=a['statistics']['posterior'];answers[label]=dict(**{k:v for k,v in a.items() if k!='statistics'},truth=dict(positive_candidate=truth in posterior,exact_mode=truth==a['mode'],posterior=posterior.get(truth,0.)))
    cases.append(encode(dict(target_index=old['target_index'],source_index=old['source_index'],fold=old['fold'],observation_index=old['observation_index'],original_reference=reference,changed=old['changed'],status='COMPLETE',analyses=answers,RAW_probability=rawprob,RAW_probability_positive=bool(rawprob),RAW_probability_float=float(rawprob))))
savegz(O/'case_records.jsonl.gz',cases);s=summarize(cases,fits,len(vectors));s.update(training_occurrences=500,training_groups=400,seconds=time.perf_counter()-T,memory=memory(),NumPy_version=np.__version__);dump(O/'summary.json',s);print(s['predictions'])
