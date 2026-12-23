from pathlib import Path
from fractions import Fraction as F
from collections import Counter,defaultdict
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.E272_control_spec import CHANNELS,PRIORS,encode,select_indices,restore_opportunity,summarize
from tools.E268_control_spec import restore_channel
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from src.statistics.open_vocabulary_channel_decoder import OpenVocabularyChannelDecoder as Decoder,UnicodeEOSWordSource,InverseResourceLimit
from src.statistics.surface_density_comparison import compare_probabilities

def aggregate(vector,channel,prior):
    masses={x['canonical']:F(*x['channel_probabilities'][channel])*F(*x['source_priors'][prior]) for x in vector};z=sum(masses.values(),F());mode=min(masses,key=lambda w:(-masses[w],w)) if masses else None;lengths=defaultdict(F)
    for w,m in masses.items():lengths[len(w)]+=m
    return dict(positive_canonical_words=len(masses),evidence=z,supported=bool(z),mode=mode,max_word_posterior=masses[mode]/z if z else None,length_posterior={n:m/z for n,m in sorted(lengths.items())} if z else {}),{w:m/z for w,m in masses.items()} if z else {}

if __name__=='__main__':
    o=Path('results/E272/v1');reg=load('data/metadata/E272_preregistration.json');begin=time.perf_counter()
    for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
    assert not (o/'summary.json').exists();source=readgz('data/processed/E013/v1/aligned_records.jsonl.gz');oldmodels=[r for r in readgz('results/E267/v1/fold_models.jsonl.gz') if r['variant']=='FULL_POSITION'];newmodels=readgz('results/E271/v1/fitted_models.jsonl.gz');canmodels=readgz('results/E269/v1/canonical_source_models.jsonl.gz');rawmodels=readgz('results/E270/v1/RAW_source_models.jsonl.gz');selected=select_indices(source,oldmodels);assert len(selected)==500
    oldpilot={r['source_index'] for r in readgz('results/E268/v1/selected_targets.jsonl.gz')};targets=[dict(target_index=j,fold=f,source_index=i,old_pilot_overlap=i in oldpilot,original_reference=source[i]) for j,(f,i) in enumerate(selected)];savegz(o/'selected_targets.jsonl.gz',targets)
    observations=[];cases=[];reused=[];cache={}
    for mr,nm in zip(oldmodels,newmodels):
        held=mr['fold'];assert nm['fold']==held;wc=Counter(source[i]['dipl'] for i in mr['fitting_source_indices']);rawcounts=Counter(source[i]['facs'] for i in mr['fitting_source_indices']);channels={'OLD_POSITION':restore_channel(mr),'OPPORTUNITY_POSITION':restore_opportunity(nm)};d=Decoder(channels['OPPORTUNITY_POSITION'],wc);rawsource=UnicodeEOSWordSource(rawcounts)
        assert encode(d.source.model_counts())==canmodels[held]['source'];assert encode(rawsource.model_counts())==rawmodels[held]['source'];reused.append(dict(fold=held,canonical_source_matches_sealed=True,RAW_source_matches_sealed=True))
        rawden=F(sum(rawcounts.values()))+F(len(rawcounts),2)
        for t in targets:
            if t['fold']!=held:continue
            raw=t['original_reference']['facs'];key=(held,raw);base=dict(**t,changed=bool(t['original_reference']['spans']))
            if key not in cache:
                try:
                    words,prefixes=d.canonical_preimages(raw);vector=[]
                    for w in words:
                        probabilities={c:channels[c].probability(raw,w) for c in CHANNELS};assert all(probabilities.values());vector.append(encode(dict(canonical=w,source_priors={p:d.source_probability(w,p) for p in PRIORS},channel_probabilities=probabilities)))
                    oi=len(observations);observations.append(dict(observation_index=oi,fold=held,surface=raw,prefix_states=prefixes,candidates=vector));cache[key]=dict(status='COMPLETE',observation_index=oi)
                except InverseResourceLimit as e:cache[key]=dict(status='RESOURCE_LIMIT',reason=str(e))
            cached=cache[key]
            if cached['status']!='COMPLETE':cases.append(dict(**base,**cached))
            else:
                obs=observations[cached['observation_index']];rawEOS=rawsource.probability(raw);rawPs={'OPEN_M2':rawEOS,'LEX90_M2_10':rawEOS/10+F(9,10)*(rawcounts[raw]+F(1,2))/rawden if raw in rawcounts else rawEOS/10};analyses={}
                for c in CHANNELS:
                    for p in PRIORS:
                        a,post=aggregate(obs['candidates'],c,p)
                        # Only now inspect the canonical answer for evaluation.
                        truth=t['original_reference']['dipl'];a['truth']=dict(positive_candidate=truth in post,exact_mode=a['mode']==truth,posterior=post.get(truth,F()),in_training_vocabulary=truth in wc);a['comparison']=compare_probabilities(a['evidence'],rawPs[p]);analyses[c+'/'+p]=encode(a)
                cases.append(dict(**base,**cached,analyses=analyses))
            if len(cases)%25==0:
                savegz(o/'case_progress.jsonl.gz',cases);savegz(o/'observation_progress.jsonl.gz',observations);dump(o/'progress.json',dict(cases=len(cases),unique_observations=len(observations),seconds=time.perf_counter()-begin));print(load(o/'progress.json'),flush=True)
            if time.perf_counter()-begin>1800:
                savegz(o/'incomplete_cases.jsonl.gz',cases);savegz(o/'incomplete_observations.jsonl.gz',observations);dump(o/'incomplete.json',dict(gates_not_scored=True,reason='phase time cap',cases=len(cases)));sys.exit(2)
        dump(o/'reused_models.json',reused)
    assert len(cases)==500;savegz(o/'case_records.jsonl.gz',cases);savegz(o/'observation_vectors.jsonl.gz',observations);s=summarize(cases);s['old_pilot_overlap_cases']=sum(t['old_pilot_overlap'] for t in targets);s['unique_completed_observations']=len(observations);s['unique_candidate_vectors']=sum(len(r['candidates']) for r in observations);dump(o/'summary.json',s);dump(o/'execution.json',dict(seconds=time.perf_counter()-begin));print(s['predictions'])
