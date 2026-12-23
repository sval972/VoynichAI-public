from collections import defaultdict
from math import log2,inf

def decision(stats):
    posterior=stats['posterior'];maximum=max(posterior.values(),default=0.)
    tied=sorted(w for w,p in posterior.items() if maximum-p<=1e-12)
    return dict(evidence=stats['evidence'],supported=bool(stats['evidence']),mode=tied[0] if tied else None,max_word_posterior=maximum if tied else None,tied_mode_words=tied)

def bit_metrics(cases,label,which,finite_only=False):
    selected=[r for r in cases if not finite_only or r['analyses'][label]['evidence']>0 and r['RAW_probability_positive']]
    if not selected:return dict(records=0,pages=0,bits_per_word=None,equal_page_bits_per_word=None)
    values=defaultdict(list)
    for r in selected:
        p=r['analyses'][label]['evidence'] if which=='CANONICAL' else r['RAW_probability_float']
        loss=-log2(p) if p>0 else inf;values[r['original_reference']['page_event_path']].append(loss)
    token=sum(sum(v) for v in values.values())/len(selected);page=sum(sum(v)/len(v) for v in values.values())/len(values)
    return dict(records=len(selected),pages=len(values),bits_per_word='INFINITE' if token==inf else token,equal_page_bits_per_word='INFINITE' if page==inf else page)

def summarize(cases,fits,query_count):
    groups={}
    for label in ['UNIFORM','LATENT']:
        groups[label]={}
        for scope in ['ALL','CHANGED','UNCHANGED']:
            selected=[r for r in cases if scope=='ALL' or r['changed']==(scope=='CHANGED')];aa=[r['analyses'][label] for r in selected]
            groups[label][scope]=dict(records=len(selected),exact=sum(a['truth']['exact_mode'] for a in aa),supported=sum(a['supported'] for a in aa),truth_outside_positive_candidates=sum(not a['truth']['positive_candidate'] for a in aa),wrong_ge99pct=sum(not a['truth']['exact_mode'] and a['max_word_posterior'] is not None and a['max_word_posterior']>=.99 for a in aa),multiple_mode_ties=sum(len(a['tied_mode_words'])>1 for a in aa),full_CANONICAL=bit_metrics(selected,label,'CANONICAL'),full_RAW=bit_metrics(selected,label,'RAW'),common_support_CANONICAL=bit_metrics(selected,label,'CANONICAL',True),common_support_RAW=bit_metrics(selected,label,'RAW',True))
    complete=len(cases)==500 and query_count==427 and len(fits)==5
    progress=all(len(f['fit']['trace'])==61 and all(b['penalized_objective']>=a['penalized_objective']-1e-7 for a,b in zip(f['fit']['trace'],f['fit']['trace'][1:])) and f['fit']['trace'][-1]['penalized_objective']>=f['fit']['trace'][0]['penalized_objective']+.001 for f in fits)
    lat=groups['LATENT'];uni=groups['UNIFORM'];density=lat['ALL'];convert=lambda n:inf if n=='INFINITE' else n
    fullbetter=density['supported']==500 and all(convert(density['full_CANONICAL'][k])<convert(density['full_RAW'][k]) for k in ['bits_per_word','equal_page_bits_per_word']) if complete else False
    pred=dict(all_fits_queries_complete_and_penalized_progress=complete and progress,latent_exact425_all100_changed=lat['ALL']['exact']>=425 and lat['CHANGED']['exact']>=100,latent_changed_exceeds_uniform=lat['CHANGED']['exact']>uni['CHANGED']['exact'],latent_full_support_density_beats_RAW=fullbetter)
    return dict(groups=groups,predictions=pred,joint_descriptive_pass=all(pred.values()),evaluation_queries=query_count,evaluation_cases=len(cases),no_expansion_spellings_or_occurrence_paths_in_fit=True,known_closed_dictionary_literal_marker_and_source_identity_supervision=True,repeated_exposed_development_targets=True,floating_tie_tolerance=1e-12,no_native_or_calibrated_confidence_claim=True)
