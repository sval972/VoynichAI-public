from pathlib import Path
from fractions import Fraction as F
from math import exp
import sys,time,gc,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from tools.E269_control_spec import encode
from tools.E286_control_spec import decision,summarize
from tools.E282_process_memory import memory
from src.statistics.sparse_spelling_rule_channel import SparseRuleDecoder
from src.statistics.latent_abbreviation_channel import LatentSupportError
T=time.perf_counter();O=Path('results/E286/v1');reg=load('data/metadata/E286_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not O.exists();O.mkdir(parents=True)
suite=unittest.TestSuite([unittest.defaultTestLoader.discover('tests',pattern='test_sparse_spelling_rule_channel.py'),unittest.defaultTestLoader.discover('tests',pattern='test_E283_density_and_ties.py')]);f=unittest.TextTestRunner(verbosity=1).run(suite);dump(O/'fixtures.json',dict(tests=f.testsRun,errors=len(f.errors),failures=len(f.failures),pass_=f.wasSuccessful()));assert f.wasSuccessful() and f.testsRun==39
lexicons=readgz('results/E280/v1/fold_lexicons.jsonl.gz');training=readgz('results/E280/v1/candidate_rows.jsonl.gz');proposals=readgz('results/E284/v1/proposals.jsonl.gz');fits=[]
def prior(lex):return [(r['word'],F(2*r['count']+1,lex['lexical_denominator'])) for r in lex['word_counts']]
def rules(fold):return tuple((r['spelling'],r['unit']) for r in proposals if r['fold']==fold and r['status']=='PROPOSED')
class CheckpointDecoder(SparseRuleDecoder):
    def __init__(self,lex,fold):super().__init__(prior(lex),lex['marker_units'],8,rules(fold),F(1,1000),150000,100000);self.fold=fold;self.calls=0
    def expectation(self,observations,theta):
        if time.perf_counter()-T>1800:raise RuntimeError('registered thirty-minute producer cap')
        result=super().expectation(observations,theta);self.calls+=1
        if self.calls%5==0:
            p=dict(fold=self.fold,expectation_calls=self.calls,theta=theta,log_likelihood=result['log_likelihood'],penalized_objective=result['penalized_objective'],seconds=time.perf_counter()-T,memory=memory());dump(O/f'fold_{self.fold}_checkpoint.json',p);print({k:v for k,v in p.items() if k not in ['theta','memory']},flush=True)
        return result
try:
    for lex in lexicons:
        fold=lex['fold'];data=[(r['surface'],r['count']) for r in training if r['fold']==fold];decoder=CheckpointDecoder(lex,fold);fit=decoder.fit(data,60)
        fits.append(encode(dict(fold=fold,selected_occurrences=sum(n for raw,n in data),unique_observations=len(data),rules=rules(fold),units=lex['marker_units'],bound=8,background=F(1,1000),fit=fit,evaluation_weights_binary64=[exp(t) for t in fit['theta']],literal_weight=1.,ridge=1.,memory=memory())));savegz(O/'fitted_models_progress.jsonl.gz',fits);del decoder,fit;gc.collect();print(dict(fold_complete=fold,seconds=time.perf_counter()-T),flush=True)
except Exception as e:dump(O/'incomplete.json',dict(phase='FIT',reason=repr(e),completed_folds=len(fits),gates_not_scored=True,seconds=time.perf_counter()-T));raise
savegz(O/'fitted_models.jsonl.gz',fits);dump(O/'fit_completed_before_target_queries.json',dict(folds=5,seconds=time.perf_counter()-T,no_target_observations_read_before_fit=True,no_annotation_assessment_read_for_rule_selection=True))
oldobs=readgz('results/E272/v1/observation_vectors.jsonl.gz');queries=[dict(observation_index=q['observation_index'],fold=q['fold'],surface=q['surface']) for q in oldobs];del oldobs;dump(O/'evaluation_queries.json',queries);vectors=[];cache={}
try:
    for lex,fit in zip(lexicons,fits):
        fold=lex['fold'];common=(prior(lex),lex['marker_units'],8);background=SparseRuleDecoder(*common,(),F(1,1000),150000,100000);decoder=SparseRuleDecoder(*common,rules(fold),F(1,1000),150000,100000)
        for query in [q for q in queries if q['fold']==fold]:
            if time.perf_counter()-T>1800:raise RuntimeError('registered thirty-minute producer cap')
            analyses={}
            for label,model,theta in [('BACKGROUND_ONLY',background,[]),('TOPRULE_UNIFORM',decoder,[0.]*len(rules(fold))),('TOPRULE_LATENT',decoder,fit['fit']['theta'])]:
                try:stats=model.observation_statistics(query['surface'],theta)
                except LatentSupportError:
                    compiled=model.compile(query['surface']);assert compiled['candidates']==0
                    stats=dict(evidence=0.,posterior={},conditional_probabilities={},context_counts={},chosen_rules=[0.]*len(model.channel.rules),chosen_background=[0.]*(len(model.channel.units)*8),groups=0,inverse_states=compiled['states'])
                analyses[label]=dict(**decision(stats),statistics=stats)
            assert len({tuple(sorted(a['statistics']['posterior'])) for a in analyses.values()})==1
            vector=dict(**query,status='COMPLETE',analyses=analyses);vectors.append(vector);cache[query['observation_index']]=vector
            if len(vectors)%25==0:savegz(O/'observation_progress.jsonl.gz',encode(vectors));print(dict(evaluation_queries=len(vectors),seconds=time.perf_counter()-T),flush=True)
        del background,decoder;gc.collect()
except Exception as e:savegz(O/'incomplete_observations.jsonl.gz',encode(vectors));dump(O/'incomplete.json',dict(phase='EVALUATION',reason=repr(e),observations=len(vectors),gates_not_scored=True,seconds=time.perf_counter()-T));raise
assert len(vectors)==427;savegz(O/'observation_vectors.jsonl.gz',encode(vectors))
oldcases=readgz('results/E272/v1/case_records.jsonl.gz');cases=[]
for old in oldcases:
    reference=old['original_reference'];truth=reference['dipl'];rawprob=F(*old['analyses']['OPPORTUNITY_POSITION/LEX90_M2_10']['comparison']['RAW_probability']);answers={}
    for label,a in cache[old['observation_index']]['analyses'].items():
        posterior=a['statistics']['posterior'];answers[label]=dict(**{k:v for k,v in a.items() if k!='statistics'},truth=dict(positive_candidate=truth in posterior,exact_mode=truth==a['mode'],posterior=posterior.get(truth,0.)))
    cases.append(encode(dict(target_index=old['target_index'],source_index=old['source_index'],fold=old['fold'],observation_index=old['observation_index'],original_reference=reference,changed=old['changed'],status='COMPLETE',analyses=answers,RAW_probability=rawprob,RAW_probability_positive=bool(rawprob),RAW_probability_float=float(rawprob))))
assert len(cases)==500;savegz(O/'case_records.jsonl.gz',cases);s=summarize(cases,fits,len(vectors));s.update(training_occurrences=500,training_groups=400,proposal_rules=sum(len(rules(fold)) for fold in range(5)),seconds=time.perf_counter()-T,memory=memory());dump(O/'summary.json',s);print(s['predictions'])
