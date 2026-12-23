from tools.E283_control_spec import decision,bit_metrics
LABELS=('BACKGROUND_ONLY','TOPRULE_UNIFORM','TOPRULE_LATENT')

def summarize(cases,fits,query_count):
    groups={}
    for label in LABELS:
        groups[label]={}
        for scope in ['ALL','CHANGED','UNCHANGED']:
            selected=[r for r in cases if scope=='ALL' or r['changed']==(scope=='CHANGED')];aa=[r['analyses'][label] for r in selected]
            groups[label][scope]=dict(records=len(selected),exact=sum(a['truth']['exact_mode'] for a in aa),supported=sum(a['supported'] for a in aa),truth_outside_positive_candidates=sum(not a['truth']['positive_candidate'] for a in aa),wrong_ge99pct=sum(not a['truth']['exact_mode'] and a['max_word_posterior'] is not None and a['max_word_posterior']>=.99 for a in aa),multiple_mode_ties=sum(len(a['tied_mode_words'])>1 for a in aa),full_CANONICAL=bit_metrics(selected,label,'CANONICAL'),full_RAW=bit_metrics(selected,label,'RAW'),common_support_CANONICAL=bit_metrics(selected,label,'CANONICAL',True),common_support_RAW=bit_metrics(selected,label,'RAW',True))
    complete=len(cases)==500 and query_count==427 and len(fits)==5
    progress=all(len(f['fit']['trace'])==61 and all(b['penalized_objective']>=a['penalized_objective']-1e-7 for a,b in zip(f['fit']['trace'],f['fit']['trace'][1:])) and f['fit']['trace'][-1]['penalized_objective']>=f['fit']['trace'][0]['penalized_objective']+.001 for f in fits)
    lat=groups['TOPRULE_LATENT'];bg=groups['BACKGROUND_ONLY'];uniform=groups['TOPRULE_UNIFORM']
    density=all(lat['ALL']['common_support_CANONICAL']['records']==g['ALL']['common_support_CANONICAL']['records'] and lat['ALL']['common_support_CANONICAL']['records']>0 and all(lat['ALL']['common_support_CANONICAL'][k]<g['ALL']['common_support_CANONICAL'][k] for k in ['bits_per_word','equal_page_bits_per_word']) for g in [bg,uniform])
    pred=dict(all_fits_queries_complete_and_penalized_progress=complete and progress,latent_exact378_all125_changed=lat['ALL']['exact']>=378 and lat['CHANGED']['exact']>=125,latent_changed_gain_ge10_over_background=lat['CHANGED']['exact']>=bg['CHANGED']['exact']+10,latent_common_support_density_beats_background_and_uniform=density,latent_wrong_ge99pct_le5=lat['ALL']['wrong_ge99pct']<=5)
    return dict(groups=groups,predictions=pred,joint_descriptive_pass=all(pred.values()),evaluation_queries=query_count,evaluation_cases=len(cases),same_closed_prior_and_fixed_background_all_models=True,all_eligible_proposals_used_including_annotation_mismatches=True,no_occurrence_answers_or_paths_in_fit=True,known_language_dictionary_literal_marker_supervision=True,repeated_exposed_development_targets=True,common_support_not_full_data_density_success=True,floating_tie_tolerance=1e-12,no_native_or_calibrated_confidence_claim=True)
