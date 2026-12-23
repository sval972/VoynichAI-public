"""Hand-specified synthetic certificates; never evaluate the actual26/47models."""
from pathlib import Path
import sys,json,copy
from decimal import Decimal as D
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E843_io as io
from tools.E843_assessment import assess,METRICS
from tools.E843_verify import verify
def fixture(m,h,a):
 values=dict(event_probability=h,single_window_any_letter_probability='0.01',single_window_specified_letter_probability='0.001',expected_window_count='0.02',approximation_probability=a,poisson_probability='0.019')
 p=dict(m=m,r=8,n=8,windows=1,event_scope='ANY_LETTER_CONTIGUOUS_RUN_AT_LEAST_R_UNIFORM_IID',precision=100,guard_precision=134,safe_probability=str(D(1)-D(h)),mass_balance_absolute_error='0',no_native_or_language_inference=True,**values)
 b=dict(m=m,r=8,n=8,windows=1,reference_precision=90,no_native_or_language_inference=True,**{k:dict(lower=v,upper=v) for k,v in values.items()})
 return p,b
reg=dict(alphabet_sizes=[26,47],run_length=8,stream_lengths=[8],expected_cells=2,max_absolute_interval_width='1e-70',relative_error_tolerance='0.10',specification_ratio_prediction_lower='10',published_table13=[dict(n=8,printed='0.11')],SYNTHETIC_NOT_A_MODEL_RESULT=True)
cases=[]
for mode in ['approx_not_exact_rounding','ratio_equal_threshold','ratio_unknown','rounding_incompatible','rounding_boundary_unknown','closed_endpoint']:
 p26,b26=fixture(26,'0.1','0.11');p47,b47=fixture(47,'0.005','0.0055');r=copy.deepcopy(reg)
 if mode=='ratio_equal_threshold':p47,b47=fixture(47,'0.01','0.011')
 elif mode=='ratio_unknown':
  p47,b47=fixture(47,'0.01','0.011');b26['event_probability']=dict(lower='0.099',upper='0.101');b47['event_probability']=dict(lower='0.0099',upper='0.0101')
 elif mode=='rounding_incompatible':r['published_table13'][0]['printed']='0.09'
 elif mode=='rounding_boundary_unknown':
  p26,b26=fixture(26,'0.1','0.105');b26['approximation_probability']=dict(lower='0.1049',upper='0.1051');r['published_table13'][0]['printed']='0.10'
 elif mode=='closed_endpoint':p26,b26=fixture(26,'0.1','0.105');r['published_table13'][0]['printed']='0.10'
 points=[p26,p47];bounds=[b26,b47];out=assess(points,bounds,r);assert verify(points,bounds,r,out)
 if mode=='approx_not_exact_rounding':assert out['published_rounding_prediction_all'] and out['specification_prediction_all'] and out['relative_tolerance_prediction_all']
 elif mode=='ratio_equal_threshold':assert out['specification_comparison'][0]['prediction']=='FAIL'
 elif mode=='ratio_unknown':assert out['specification_comparison'][0]['prediction']=='UNKNOWN' and out['P1']=='CALCULATION_NOT_QUALIFIED'
 elif mode=='rounding_incompatible':assert out['published_rounding'][0]['status']=='INCOMPATIBLE_WITH_DECLARED_ROUNDING'
 elif mode=='rounding_boundary_unknown':assert out['published_rounding'][0]['status']=='UNKNOWN_BOUNDARY'
 elif mode=='closed_endpoint':assert out['published_rounding_prediction_all']
 cases.append(dict(case=mode,P1=out['P1'],rounding=out['published_rounding'][0]['status'],specification=out['specification_comparison'][0]['prediction']))
io.write(io.BASE+'/assessment_qualification.json',dict(utc=io.now(),status='PASS',cases=cases,hand_specified_dummy_probabilities_not_uniform_model_evaluations=True,no_actual26_47_probability_grid_computed=True,no_source_or_native_body=True))
print(json.dumps(dict(status='PASS',synthetic_assessment_cases=len(cases))))
