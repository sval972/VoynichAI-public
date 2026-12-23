from pathlib import Path
from hashlib import sha256
from fractions import Fraction as F
from collections import defaultdict
from tools.E269_control_spec import encode
from tools.E270_control_spec import metrics
from src.statistics.opportunity_abbreviation_channel import OpportunityAbbreviationChannel

def select_fit(source,model,count=100):
    ranked=sorted(model['fitting_source_indices'],key=lambda i:(sha256(('E278-unpaired-fit-v1\0'+source[i]['record_id']).encode('utf-8')).digest(),i))
    if len(ranked)<count:raise ValueError('insufficient registered fitting occurrences')
    selected=ranked[:count];assert not set(selected)&set(model['target_source_indices']);return selected

def exact_channel(markers,weights):
    c=OpportunityAbbreviationChannel(markers,'OPPORTUNITY_POOL');c.fits={'POOL':{'weights':tuple(weights)}};return c

def aggregate(vector,channel):
    if len({r['canonical'] for r in vector})!=len(vector) or len({r['surface'] for r in vector})>1:raise ValueError('unique candidates for one observed surface required')
    candidates=[];masses={}
    for r in vector:
        word=r['canonical'];q=channel.probability(r['surface'],word);prior=F(*r['prior']);assert q>0 and prior>0
        masses[word]=q*prior;candidates.append(dict(canonical=word,channel_probability=q,source_prior=prior,joint_mass=q*prior))
    z=sum(masses.values(),F());mode=min(masses,key=lambda w:(-masses[w],w)) if masses else None
    return dict(evidence=z,supported=bool(z),mode=mode,max_word_posterior=masses[mode]/z if z else None,candidates=[dict(**r,posterior=r['joint_mass']/z) for r in candidates])

def summarize(cases,fits):
    out={}
    for label in ['UNIFORM','LATENT']:
        out[label]={}
        for scope in ['ALL','CHANGED','UNCHANGED']:
            selected=[r for r in cases if scope=='ALL' or r['changed']==(scope=='CHANGED')];aa=[r['analyses'][label] for r in selected];finite=[dict(original_reference=r['original_reference'],comparison=r['analyses'][label]['comparison']) for r in selected if r['analyses'][label]['comparison']['comparison_status']=='FINITE']
            out[label][scope]=dict(records=len(selected),exact=sum(a['truth']['exact_mode'] for a in aa),supported=sum(a['supported'] for a in aa),truth_not_positive=sum(not a['truth']['positive_candidate'] for a in aa),wrong_ge99pct=sum(not a['truth']['exact_mode'] and a['max_word_posterior'] is not None and F(*a['max_word_posterior'])>=F(99,100) for a in aa),full_canonical_loss_infinite=any(not a['supported'] for a in aa),full_RAW_loss_infinite=any(not F(*a['comparison']['RAW_probability']) for a in aa),finite_comparison_records=len(finite),finite_canonical_metrics=metrics(finite,'canonical'),finite_RAW_metrics=metrics(finite,'RAW'))
    finite_ids={label:{r['target_index'] for r in cases if r['analyses'][label]['comparison']['comparison_status']=='FINITE'} for label in ['UNIFORM','LATENT']};assert finite_ids['UNIFORM']==finite_ids['LATENT'],'common-support comparison requires identical cases'
    lat=out['LATENT'];uni=out['UNIFORM'];complete=len(cases)==500 and len(fits)==5 and all(f['selected_occurrences']==100 for f in fits)
    fitgate=all(all(b['penalized_objective']>=a['penalized_objective']-1e-7 for a,b in zip(f['fit']['trace'],f['fit']['trace'][1:])) and f['fit']['trace'][-1]['penalized_objective']>=f['fit']['trace'][0]['penalized_objective']+.001 for f in fits)
    pred=dict(all_registered_fits_queries_complete=complete,EM_penalized_progress_all_folds=fitgate,latent_exact_95pct_all_90pct_changed=lat['ALL']['exact']>=475 and lat['CHANGED']['exact']>=163,latent_exact_exceeds_uniform=lat['ALL']['exact']>uni['ALL']['exact'],latent_common_support_density_beats_uniform=lat['ALL']['finite_comparison_records']==uni['ALL']['finite_comparison_records'] and all(lat['ALL']['finite_canonical_metrics'][k]<uni['ALL']['finite_canonical_metrics'][k] for k in ['bits_per_surface','equal_page_bits_per_surface']))
    return dict(groups=out,predictions=pred,joint_descriptive_pass=all(pred.values()),known_topology_source_identity_and_source_prior=True,paired_action_labels_absent_from_rate_fit=True,smaller_latent_training_budget_than_supervised_comparator=True,repeated_exposed_historical_development_targets=True,common_support_diagnostic_not_full_density_success=True,no_native_or_calibrated_confidence_claim=True)
