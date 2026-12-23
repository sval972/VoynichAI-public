from collections import Counter
from tools.E269_control_spec import encode

KEY='OPPORTUNITY_POSITION/LEX90_M2_10'

def summarize(cases,corpus_oracle,sample_oracle):
    groups={}
    for key in cases[0]['model_diagnostics']:
        ds=[r['model_diagnostics'][key] for r in cases];groups[key]=dict(category_counts=dict(sorted(Counter(d['category'] for d in ds).items())),wrong_supported_seen_true_unseen_mode=sum(d['wrong_supported_seen_true_unseen_mode'] for d in ds),true_pair_seen_cases=sum(d['true_pair_training_count']>0 for d in ds),training_raw_collision_cases=sum(d['training_raw_alternatives']>=2 for d in ds))
    lookup=dict(cases=len(cases),supported=sum(r['RAW_LOOKUP']['supported'] for r in cases),abstentions=sum(not r['RAW_LOOKUP']['supported'] for r in cases),exact=sum(r['RAW_LOOKUP']['exact_mode'] for r in cases),wrong_supported=sum(r['RAW_LOOKUP']['supported'] and not r['RAW_LOOKUP']['exact_mode'] for r in cases))
    pred=dict(seen_true_unseen_chosen_pair_among_supported_mistakes=groups[KEY]['wrong_supported_seen_true_unseen_mode']>=1,selected_training_raw_collision_exists=groups[KEY]['training_raw_collision_cases']>=1,full_corpus_single_word_map_has_unavoidable_error=corpus_oracle['minimum_errors']>=1,RAW_lookup_exact_less_than_sealed492=lookup['exact']<492)
    return encode(dict(case_records=len(cases),model_diagnostics=groups,RAW_LOOKUP=lookup,full_corpus_single_map_oracle=corpus_oracle,sample_fold_raw_oracle=sample_oracle,predictions=pred,joint_descriptive_pass=all(pred.values()),oracle_uses_answers_not_decoder=True,same_previously_exposed_historical_source=True,no_native_or_calibrated_confidence_claim=True))
