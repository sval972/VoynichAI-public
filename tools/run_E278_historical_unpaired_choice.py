from pathlib import Path
from collections import Counter
from fractions import Fraction as F
from math import exp
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from tools.E278_control_spec import select_fit,exact_channel,aggregate,summarize,encode
from src.statistics.latent_abbreviation_channel import LatentAbbreviationChannel
from src.statistics.open_vocabulary_channel_decoder import OpenVocabularyChannelDecoder
from src.statistics.surface_density_comparison import compare_probabilities

class PhaseLimit(RuntimeError):pass

class CheckpointChannel(LatentAbbreviationChannel):
    def __init__(self,markers,fold,out,start):super().__init__(markers);self.fold=fold;self.out=out;self.start=start;self.calls=0
    def expectation(self,observations,theta):
        if time.perf_counter()-self.start>900:raise PhaseLimit('registered 15minute phase cap')
        result=super().expectation(observations,theta);self.calls+=1
        if self.calls%5==0:
            p=dict(fold=self.fold,expectation_calls=self.calls,theta=theta,log_likelihood=result['log_likelihood'],penalized_objective=result['penalized_objective'],mask_counts=result['mask_counts'],chosen=result['chosen'],seconds=time.perf_counter()-self.start)
            dump(self.out/f'fold_{self.fold}_checkpoint.json',encode(p));print({k:v for k,v in p.items() if k not in ['theta','mask_counts','chosen']},flush=True)
        return result

T=time.perf_counter();O=Path('results/E278/v1');reg=load('data/metadata/E278_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not O.exists();O.mkdir(parents=True)
source=readgz('data/processed/E013/v1/aligned_records.jsonl.gz');models=[m for m in readgz('results/E267/v1/fold_models.jsonl.gz') if m['variant']=='FULL_POSITION'];source_models=readgz('results/E269/v1/canonical_source_models.jsonl.gz');fit_inputs=[];selection=[];fits=[];fitted={}
assert len(models)==5 and [m['fold'] for m in models]==list(range(5))
try:
    for model in models:
        fold=model['fold'];ids=select_fit(source,model);markers=model['model']['markers'];wc=Counter(source[i]['dipl'] for i in model['fitting_source_indices'])
        baseline=exact_channel(markers,[F(1)]*len(markers));decoder=OpenVocabularyChannelDecoder(baseline,wc)
        assert encode(decoder.source.model_counts())==source_models[fold]['source']
        selection.append(dict(fold=fold,source_indices=ids,record_ids=[source[i]['record_id'] for i in ids],known_marker_topology=markers,canonical_prior_reconstructed_from_fitting_pages_only=True))
        # These are the only occurrence fields passed into rate fitting.
        raw_counts=Counter(source[i]['facs'] for i in ids);observations=[]
        for raw,count in sorted(raw_counts.items()):
            words,prefixes=decoder.canonical_preimages(raw);candidates=[(w,decoder.source_probability(w,'LEX90_M2_10')) for w in words]
            assert candidates and all(p>0 for w,p in candidates)
            observations.append((raw,count,candidates));fit_inputs.append(encode(dict(fold=fold,surface=raw,count=count,prefix_states=prefixes,candidates=[dict(canonical=w,source_prior=p) for w,p in candidates])))
        savegz(O/'fit_observations_progress.jsonl.gz',fit_inputs);dump(O/'fit_selection_progress.json',selection)
        channel=CheckpointChannel(markers,fold,O,T);fit=channel.fit(observations,60);weights=tuple(F.from_float(exp(x)) for x in fit['theta']);fitted[fold]={'UNIFORM':baseline,'LATENT':exact_channel(markers,weights)}
        fits.append(encode(dict(fold=fold,markers=markers,selected_occurrences=len(ids),unique_observations=len(raw_counts),fit=fit,declared_evaluation_weights=weights,weights_are_exact_IEEE_exp_dyadics=True)));savegz(O/'fitted_models_progress.jsonl.gz',fits)
        print(dict(fold_completed=fold,seconds=time.perf_counter()-T),flush=True)
except Exception as e:
    dump(O/'incomplete.json',dict(phase='FIT',reason=repr(e),completed_folds=len(fits),gates_not_scored=True,seconds=time.perf_counter()-T));raise
savegz(O/'fit_observations.jsonl.gz',fit_inputs);dump(O/'fit_selection.json',selection);savegz(O/'fitted_models.jsonl.gz',fits)
# Frozen earlier candidate lists/priors. Final answers enter only assessment below.
oldobs=readgz('results/E272/v1/observation_vectors.jsonl.gz');oldcases=readgz('results/E272/v1/case_records.jsonl.gz');outobs=[];cache={};cases=[]
try:
    for obs in oldobs:
        fold=obs['fold'];assert [list(m) for m in fitted[fold]['LATENT'].markers]==models[fold]['model']['markers']
        vector=[dict(surface=obs['surface'],canonical=r['canonical'],prior=r['source_priors']['LEX90_M2_10']) for r in obs['candidates']]
        analyses={label:aggregate(vector,c) for label,c in fitted[fold].items()};cache[obs['observation_index']]=analyses
        outobs.append(encode(dict(observation_index=obs['observation_index'],fold=fold,surface=obs['surface'],analyses=analyses)))
        if len(outobs)%25==0:
            savegz(O/'observation_progress.jsonl.gz',outobs);print(dict(evaluation_observations=len(outobs),seconds=time.perf_counter()-T),flush=True)
        if time.perf_counter()-T>900:raise PhaseLimit('registered 15minute phase cap')
    savegz(O/'observation_vectors.jsonl.gz',outobs)
    for old in oldcases:
        assert old['status']=='COMPLETE';answers={};reference=old['original_reference'];truth=reference['dipl'];oldanalysis=old['analyses']['OPPORTUNITY_POSITION/LEX90_M2_10'];rawprob=F(*oldanalysis['comparison']['RAW_probability'])
        for label,a in cache[old['observation_index']].items():
            posterior={c['canonical']:c['posterior'] for c in a['candidates']}
            answers[label]=encode(dict(**{k:v for k,v in a.items() if k!='candidates'},truth=dict(positive_candidate=truth in posterior,exact_mode=a['mode']==truth,posterior=posterior.get(truth,F())),comparison=compare_probabilities(a['evidence'],rawprob)))
        cases.append(dict(target_index=old['target_index'],source_index=old['source_index'],fold=old['fold'],observation_index=old['observation_index'],original_reference=reference,changed=old['changed'],status='COMPLETE',analyses=answers))
except Exception as e:
    savegz(O/'incomplete_observations.jsonl.gz',outobs);savegz(O/'incomplete_cases.jsonl.gz',cases);dump(O/'incomplete.json',dict(phase='EVALUATION',reason=repr(e),observations=len(outobs),cases=len(cases),gates_not_scored=True));raise
assert len(cases)==500 and len(outobs)==427;savegz(O/'case_records.jsonl.gz',cases);s=summarize(cases,fits);s.update(unique_target_observations=len(outobs),training_occurrences=500,training_observation_groups=len(fit_inputs),seconds=time.perf_counter()-T);dump(O/'summary.json',s);dump(O/'execution.json',dict(seconds=time.perf_counter()-T));print(s['predictions'])
