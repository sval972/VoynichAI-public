from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction as F
from itertools import product
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.E274_control_spec import encode,describe,summarize
from tools.E272_control_spec import restore_opportunity
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from src.statistics.observed_neighbor_source import ObservedNeighborSource as Source,contiguous_pairs,predecessors
from src.statistics.open_vocabulary_channel_decoder import OpenVocabularyChannelDecoder as Decoder,InverseResourceLimit

def target_analysis(vector,model,weights):
    ps={v['canonical']:model.probability(v['canonical'],weights) for v in vector};m={v['canonical']:F(*v['channel_probabilities']['OPPORTUNITY_POSITION'])*ps[v['canonical']] for v in vector};z=sum(m.values(),F());mode=min(m,key=lambda w:(-m[w],w)) if m else None;lengths=defaultdict(F)
    for w,p in m.items():lengths[len(w)]+=p
    return dict(positive_canonical_words=len(m),evidence=z,supported=bool(z),mode=mode,max_word_posterior=m[mode]/z if z else None,length_posterior={n:p/z for n,p in sorted(lengths.items())} if z else {}),{w:p/z for w,p in m.items()} if z else {},[dict(canonical=w,context_prior=ps[w]) for w in sorted(ps)]

o=Path('results/E274/v1');reg=load('data/metadata/E274_preregistration.json');begin=time.perf_counter()
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (o/'summary.json').exists();toy=Source({'a':3,'b':1},{('a','a'):2,('a','b'):1,('b','a'):1});tw=toy.weights({'a':F(1,3),'b':F(2,3)});cm=sum((toy.probability(''.join(x),tw) for n in range(7) for x in product('ab',repeat=n)),F());survival=sum((toy.source.prefix_probability(''.join(x)) for x in product('ab',repeat=7)),F())/10;assert cm+survival==1;dump(o/'sourcefree_context_mass.json',encode(dict(weights=tw,complete_words=127,surviving_prefixes=128,complete_mass=cm,surviving_mass=survival,total_mass=cm+survival)))
source=readgz('data/processed/E013/v1/aligned_records.jsonl.gz');runs=readgz('results/E013/v1/runs.jsonl.gz');index={r['record_id']:i for i,r in enumerate(source)};prevmap=predecessors(runs,index);oldmodels=[r for r in readgz('results/E267/v1/fold_models.jsonl.gz') if r['variant']=='FULL_POSITION'];channels=readgz('results/E271/v1/fitted_models.jsonl.gz');canmodels=readgz('results/E269/v1/canonical_source_models.jsonl.gz');rawmodels=readgz('results/E270/v1/RAW_source_models.jsonl.gz');oldcases=readgz('results/E272/v1/case_records.jsonl.gz');targetvectors=readgz('results/E272/v1/observation_vectors.jsonl.gz');out=[];previous=[];contextmodels=[];cache={}
for mr,cr in zip(oldmodels,channels):
    held=mr['fold'];fit=set(mr['fitting_source_indices']);pairs=contiguous_pairs(runs,index,fit);wc=Counter(source[i]['dipl'] for i in fit);rwc=Counter(source[i]['facs'] for i in fit);pc=Counter((source[a]['dipl'],source[b]['dipl']) for a,b,_ in pairs);pr=Counter((source[a]['facs'],source[b]['facs']) for a,b,_ in pairs);can=Source(wc,pc);rawmodel=Source(rwc,pr);assert encode(can.source.model_counts())==canmodels[held]['source'] and encode(rawmodel.source.model_counts())==rawmodels[held]['source'];d=Decoder(restore_opportunity(cr),wc);contextmodels.append(encode(dict(fold=held,fitting_pair_references=pairs,canonical=can.model_counts(),RAW=rawmodel.model_counts())))
    for case in oldcases:
        if case['fold']!=held:continue
        si=case['source_index'];pre=prevmap.get(si);canweights=can.global_weights();rawweights=rawmodel.global_weights();pi=None;status='NO_PREDECESSOR';pre_ref=None
        if pre is not None:
            pre_ref=source[pre['source_index']];assert pre_ref['page_event_path']==case['original_reference']['page_event_path'] and pre_ref['line_event_path']==case['original_reference']['line_event_path'] and pre['source_index'] not in fit
            observed=pre_ref['facs'];key=(held,observed);rawweights=rawmodel.weights({observed:F(1)})
            if key not in cache:
                pi=len(previous)
                try:
                    a=d.analyze(observed,'LEX90_M2_10');ps='COMPLETE' if a['supported'] else 'ZERO_SUPPORT';previous.append(encode(dict(previous_observation_index=pi,fold=held,surface=observed,status=ps,analysis=a)))
                except InverseResourceLimit as e:previous.append(dict(previous_observation_index=pi,fold=held,surface=observed,status='RESOURCE_LIMIT',reason=str(e)))
                cache[key]=pi
            pi=cache[key];prerecord=previous[pi]
            if prerecord['status']=='COMPLETE':
                post={c['canonical']:F(*c['posterior']) for c in prerecord['analysis']['candidates']};canweights=can.weights(post);status='INTEGRATED_CONTEXT'
            elif prerecord['status']=='ZERO_SUPPORT':status='ZERO_PREVIOUS_SUPPORT'
            else:status='PREVIOUS_RESOURCE_LIMIT'
        vector=targetvectors[case['observation_index']]['candidates'];a,post,contextpriors=target_analysis(vector,can,canweights);globalA=case['analyses']['OPPORTUNITY_POSITION/LEX90_M2_10'];assert a['supported']==globalA['supported'];oldCAN=F(*globalA['evidence']);oldRAW=F(*globalA['comparison']['RAW_probability']);newRAW=rawmodel.probability(case['original_reference']['facs'],rawweights)
        # Canonical answers are consulted only after both context predictions.
        truth=case['original_reference']['dipl'];a['truth']=dict(positive_candidate=truth in post,exact_mode=a['mode']==truth,posterior=post.get(truth,F()));out.append(encode(dict(target_index=case['target_index'],fold=held,source_index=si,original_reference=case['original_reference'],changed=case['changed'],target_observation_index=case['observation_index'],context_status=status,predecessor=pre,previous_original_reference=pre_ref,previous_observation_index=pi,canonical_weights=canweights,RAW_weights=rawweights,contextual_target_priors=contextpriors,analysis=a,comparisons={'CONTEXT_CAN_vs_GLOBAL_CAN':describe(a['evidence'],oldCAN),'CONTEXT_CAN_vs_CONTEXT_RAW':describe(a['evidence'],newRAW),'CONTEXT_RAW_vs_GLOBAL_RAW':describe(newRAW,oldRAW)})))
        if len(out)%25==0:
            savegz(o/'case_progress.jsonl.gz',out);savegz(o/'previous_progress.jsonl.gz',previous);savegz(o/'context_models_progress.jsonl.gz',contextmodels);print(dict(cases=len(out),previous_unique=len(previous),seconds=time.perf_counter()-begin),flush=True)
        if time.perf_counter()-begin>1800:dump(o/'incomplete.json',dict(gates_not_scored=True,cases=len(out),reason='phase time cap'));savegz(o/'incomplete_cases.jsonl.gz',out);savegz(o/'incomplete_previous.jsonl.gz',previous);sys.exit(2)
assert len(out)==500;savegz(o/'case_records.jsonl.gz',out);savegz(o/'previous_observation_records.jsonl.gz',previous);savegz(o/'context_models.jsonl.gz',contextmodels);dump(o/'summary.json',summarize(out,previous));dump(o/'execution.json',dict(seconds=time.perf_counter()-begin));print(load(o/'summary.json')['predictions'])
