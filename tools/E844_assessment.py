from fractions import Fraction as F
from decimal import Decimal as D

COMMON=['view','N','segments','windows','initial_counts','maximum_run','maximal_qualifying_runs','matching_windows','run_records','iid_expected_exact','probability_or_p_value']
def assess(producer,reference,reg,uniform):
 assert [x['summary']['view'] for x in producer]==[x['summary']['view'] for x in reference]==reg['views']
 ok=True;rows=[]
 for a,b in zip(producer,reference):
  equal=a['sample']==b['sample'];x=a['summary'];y=b['summary'];same=all(x[k]==y[k] for k in COMMON);bound=True
  for key in ['iid','permutation']:
   lo=F(D(y[key+'_expected_bounds']['lower']));hi=F(D(y[key+'_expected_bounds']['upper']));point=F(D(x[key+'_expected_point']));bound &= lo<=point<=hi and hi-lo<=F(reg['max_expectation_interval_width'])
  ready=a['sample']['quota_met'] and b['sample']['quota_met'] and x['N']==reg['quota']
  ok &= equal and same and bound and ready
  exact=F(int(x['iid_expected_exact']['numerator']),int(x['iid_expected_exact']['denominator']))
  rows.append(dict(view=x['view'],selected_records_equal=equal,summary_equal=same,expectation_enclosures_ok=bool(bound),quota_ready=ready,run_prediction=x['maximal_qualifying_runs']>=1,iid_over_uniform_factor_gt10=exact>10*uniform,observed_matching_windows=x['matching_windows'],maximal_qualifying_runs=x['maximal_qualifying_runs'],maximum_run=x['maximum_run']))
 return dict(P1='QUALIFIED_FIXED_DEVELOPMENT_CONTROL' if ok else 'NOT_QUALIFIED_OR_NOT_READY',P2=dict(primary_run_at_least8=rows[0]['run_prediction'],iid_expectation_over_uniform_factor_gt10_both=all(x['iid_over_uniform_factor_gt10'] for x in rows)),P3='NO_NATIVE_LANGUAGE_OR_MECHANISM_INFERENCE',rows=rows,exact_arithmetic_not_population_p_value=True)
