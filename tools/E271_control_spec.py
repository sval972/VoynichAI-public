from fractions import Fraction as F
from tools.E269_control_spec import encode
from tools.E270_control_spec import metrics

CHANNELS=('OPPORTUNITY_POOL','OPPORTUNITY_POSITION')
PRIORS=('OPEN_M2','LEX90_M2_10')

def summarize(records,densities,old_E269,old_E270):
    inverse={};density={}
    for channel in CHANNELS:
        inverse[channel]={};density[channel]={}
        for prior in PRIORS:
            original=[r for r in records if r['channel']==channel and r['prior']==prior and r['kind']=='ORIGINAL'];pert=[r for r in records if r['channel']==channel and r['prior']==prior and r['kind']=='ORDER_PERTURBED'];sent=[r for r in records if r['channel']==channel and r['prior']==prior and r['kind']=='SENTINEL']
            confident=lambda r:r['analysis']['max_word_posterior'] is not None and F(*r['analysis']['max_word_posterior'])>=F(99,100)
            inverse[channel][prior]=dict(original_cases=len(original),original_exact=sum(r['truth']['exact_mode'] for r in original),original_supported=sum(r['analysis']['supported'] for r in original),truth_not_positive_candidate=sum(not r['truth']['positive_candidate'] for r in original),original_wrong_with_posterior_ge_99pct=sum(confident(r) and not r['truth']['exact_mode'] for r in original),original_true_posterior_mean=sum(float(F(*r['truth']['posterior'])) for r in original)/len(original),perturbed_changed_supported=sum(r['analysis']['supported'] and not r['identical_to_original'] for r in pert),perturbed_changed_posterior_ge_99pct=sum(confident(r) and not r['identical_to_original'] for r in pert),sentinel_supported=sum(r['analysis']['supported'] for r in sent))
            ds=[r for r in densities if r['channel']==channel and r['pair']==prior and r['kind']=='ORIGINAL'];finite=[r for r in ds if r['comparison']['comparison_status']=='FINITE']
            density[channel][prior]=dict(original_cases=len(ds),finite_original_cases=len(finite),new_canonical=metrics(finite,'canonical'),RAW=metrics(finite,'RAW'),reused_old_canonical=old_E270['comparisons'][prior]['common_original_metrics']['canonical'])
    p=density['OPPORTUNITY_POSITION'];pred=dict(position_density_beats_old_heuristic_both_priors_token_and_page=all(v['finite_original_cases']==100 and v['new_canonical']['bits_per_surface']<v['reused_old_canonical']['bits_per_surface'] and v['new_canonical']['equal_page_bits_per_surface']<v['reused_old_canonical']['equal_page_bits_per_surface'] for v in p.values()),position_mixture_density_beats_RAW_token_and_page=p['LEX90_M2_10']['finite_original_cases']==100 and p['LEX90_M2_10']['new_canonical']['bits_per_surface']<p['LEX90_M2_10']['RAW']['bits_per_surface'] and p['LEX90_M2_10']['new_canonical']['equal_page_bits_per_surface']<p['LEX90_M2_10']['RAW']['equal_page_bits_per_surface'],position_mixture_exact_at_least_old_95=inverse['OPPORTUNITY_POSITION']['LEX90_M2_10']['original_exact']>=95)
    return dict(inverse_metrics=inverse,original_surface_density=density,reused_E269_prior_metrics=old_E269['prior_metrics'],predictions=pred,joint_descriptive_pass=all(pred.values()),new_inverse_records=len(records),new_density_comparisons=len(densities),same_adaptive_pilot=True,annotated_path_supervision_not_hidden_key_learning=True,no_native_or_calibrated_confidence_claim=True)
