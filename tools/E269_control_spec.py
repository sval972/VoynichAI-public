from fractions import Fraction as F
import sys
# Exact posterior denominators can exceed the interpreter's decimal conversion
# limit. Inputs are pinned local research artifacts; retain integers exactly.
if hasattr(sys,'set_int_max_str_digits'):sys.set_int_max_str_digits(0)
PRIORS=('OPEN_M2','LEX90_M2_10')

def encode(value):
    if isinstance(value,F):return [value.numerator,value.denominator]
    if isinstance(value,dict):return {str(k):encode(v) for k,v in value.items()}
    if isinstance(value,(list,tuple)):return [encode(v) for v in value]
    return value

def summarize(records,old_summary):
    metrics={}
    for prior in PRIORS:
        original=[r for r in records if r['prior']==prior and r['kind']=='ORIGINAL'];perturbed=[r for r in records if r['prior']==prior and r['kind']=='ORDER_PERTURBED'];sentinel=[r for r in records if r['prior']==prior and r['kind']=='SENTINEL']
        confident=lambda r:r['analysis']['max_word_posterior'] is not None and F(*r['analysis']['max_word_posterior'])>=F(99,100)
        metrics[prior]=dict(original_cases=len(original),original_exact=sum(r['truth']['exact_mode'] for r in original),original_supported=sum(r['analysis']['supported'] for r in original),truth_absent_training_vocabulary=sum(not r['truth']['in_training_vocabulary'] for r in original),absent_vocabulary_truths_now_positive=sum(not r['truth']['in_training_vocabulary'] and r['truth']['positive_candidate'] for r in original),truth_not_positive_candidate=sum(not r['truth']['positive_candidate'] for r in original),source_alphabet_gap_truths=sum(r['truth']['outside_source_alphabet'] for r in original),original_wrong_with_posterior_ge_99pct=sum(confident(r) and not r['truth']['exact_mode'] for r in original),original_true_posterior_mean=sum(float(F(*r['truth']['posterior'])) for r in original)/len(original),perturbed_supported=sum(r['analysis']['supported'] for r in perturbed),perturbed_identical_cases=sum(r['identical_to_original'] for r in perturbed),perturbed_changed_supported=sum(r['analysis']['supported'] and not r['identical_to_original'] for r in perturbed),perturbed_changed_posterior_ge_99pct=sum(confident(r) and not r['identical_to_original'] for r in perturbed),sentinel_supported=sum(r['analysis']['supported'] for r in sentinel),maximum_positive_candidates=max(r['analysis']['positive_canonical_words'] for r in records if r['prior']==prior))
    old=old_summary['prior_metrics']['FREQUENCY'];assert old['truth_absent_vocabulary']==11 and old['original_exact']==87 and old['original_wrong_with_posterior_ge_99pct']==1
    predictions=dict(OPEN_positive_at_least_8_of_11_absent_truths=metrics['OPEN_M2']['absent_vocabulary_truths_now_positive']>=8,mixture_exact_at_least_old_87=metrics['LEX90_M2_10']['original_exact']>=87,mixture_wrong_ge99pct_no_more_than_old_1=metrics['LEX90_M2_10']['original_wrong_with_posterior_ge_99pct']<=1)
    return dict(prior_metrics=metrics,reused_E268_frequency_metrics=old,predictions=predictions,joint_descriptive_pass=all(predictions.values()),inverse_records=len(records),same_adaptive_pilot_as_E268=True,known_learned_channel_and_source_identity=True,no_target_text_length_or_membership_input=True,no_native_or_calibrated_confidence_claim=True)
