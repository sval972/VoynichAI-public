"""Independent exact-Fraction verification of the assessment certificate."""
from fractions import Fraction
from decimal import Decimal
NAMES=['event_probability','single_window_any_letter_probability','single_window_specified_letter_probability','expected_window_count','approximation_probability','poisson_probability']
def number(text):return Fraction(Decimal(text))
def rat(item):
 q=Fraction(int(item['numerator']),int(item['denominator']));assert str(q.numerator)==item['numerator'] and str(q.denominator)==item['denominator'];return q
def verify(points,reference,reg,claimed):
 expected=[(m,reg['run_length'],n) for m in reg['alphabet_sizes'] for n in reg['stream_lengths']];assert len(points)==len(reference)==len(expected)==reg['expected_cells'] and len(claimed['cells'])==len(expected)
 tolerance=number(reg['max_absolute_interval_width']);limit=number(reg['relative_error_tolerance']);valid=[];errors=[];signs=[];factors=[];lookup={}
 for j,key in enumerate(expected):
  p=points[j];b=reference[j];c=claimed['cells'][j];assert tuple(p[k] for k in ['m','r','n'])==tuple(b[k] for k in ['m','r','n'])==tuple(c[k] for k in ['m','r','n'])==key and p['precision']==100 and b['reference_precision']==90 and p['windows']==b['windows']==max(key[2]-key[1]+1,0)
  assert p['event_scope']=='ANY_LETTER_CONTIGUOUS_RUN_AT_LEAST_R_UNIFORM_IID' and p['no_native_or_language_inference'] is True and b['no_native_or_language_inference'] is True
  assert p['guard_precision']==120+(key[1]-1)*len(str(key[0]))
  okay=True
  for name in NAMES:
   low=number(b[name]['lower']);high=number(b[name]['upper']);assert low<=high
   inside=low<=number(p[name])<=high;narrow=high-low<=tolerance;assert c['metric_checks'][name]=={'point_inside':inside,'width_within_limit':narrow};okay=okay and inside and narrow
  balance=abs(number(p['safe_probability'])+number(p['event_probability'])-1)<=Fraction(1,10**90) and number(p['mass_balance_absolute_error'])<=Fraction(1,10**90)
  assert c['mass_balance_within_limit']==balance and c['qualified']==(okay and balance);valid.append(okay and balance)
  low=number(b['event_probability']['lower']);high=number(b['event_probability']['upper']);alow=number(b['approximation_probability']['lower']);ahigh=number(b['approximation_probability']['upper'])
  if low>0:
   upper=max(Fraction(0),ahigh-low,high-alow)/low;assert rat(c['relative_error_upper'])==upper and rat(c['approximation_over_exact_interval']['lower'])==alow/high and rat(c['approximation_over_exact_interval']['upper'])==ahigh/low
   within=upper<=limit;factor=alow/high>=Fraction(1,10) and ahigh/low<=10
  elif alow==ahigh==low==high==0:assert rat(c['relative_error_upper'])==0 and c['approximation_over_exact_interval'] is None;within=True;factor=False
  else:assert c['relative_error_upper'] is None and c['approximation_over_exact_interval'] is None;within=False;factor=False
  sign=ahigh+tolerance>=low;assert c['within_relative_tolerance']==within and c['within_factor10']==factor and c['approximation_not_below_exact_within_precision']==sign;errors.append(within);signs.append(sign);factors.append(factor);lookup[key]=b
 ready=all(valid);within=ready and all(errors)
 assert claimed['P1']==('QUALIFIED_UNIFORM_RUN_MODEL_ONLY' if ready else 'CALCULATION_NOT_QUALIFIED') and claimed['P2']==('APPROXIMATION_WITHIN_PREREGISTERED_TOLERANCE_ONLY' if within else 'FAIL_OR_UNKNOWN') and claimed['P3']=='NO_NATIVE_LANGUAGE_OR_MECHANISM_INFERENCE'
 assert claimed['sign_prediction_all']==all(signs) and claimed['relative_tolerance_prediction_all']==within and claimed['factor10_compatibility_all']==(ready and all(factors))
 assert len(claimed['published_rounding'])==len(reg['published_table13'])
 rounding=[]
 for a,row in zip(reg['published_table13'],claimed['published_rounding']):
  decimal=Decimal(a['printed']);quantum=Fraction(10)**decimal.as_tuple().exponent;lo,hi=Fraction(decimal)-quantum/2,Fraction(decimal)+quantum/2;b=lookup[(26,8,a['n'])]['approximation_probability'];x,y=number(b['lower']),number(b['upper'])
  status='COMPATIBLE_WITH_DECLARED_ROUNDING' if lo<=x and y<=hi else 'INCOMPATIBLE_WITH_DECLARED_ROUNDING' if y<lo or x>hi else 'UNKNOWN_BOUNDARY'
  assert row=={'n':a['n'],'printed':a['printed'],'status':status,'compares_paper_approximation_not_exact_overlap':True};rounding.append(status=='COMPATIBLE_WITH_DECLARED_ROUNDING')
 assert claimed['published_rounding_prediction_all']==(all(rounding) if rounding else None)
 targets=[n for n in reg['stream_lengths'] if (26,8,n) in lookup and (47,8,n) in lookup];assert len(targets)==len(claimed['specification_comparison']);passed=[]
 for n,row in zip(targets,claimed['specification_comparison']):
  x=lookup[(26,8,n)]['event_probability'];y=lookup[(47,8,n)]['event_probability'];lower=number(x['lower'])/number(y['upper']);upper=number(x['upper'])/number(y['lower']);threshold=number(reg['specification_ratio_prediction_lower']);verdict='PASS' if lower>threshold else 'FAIL' if upper<=threshold else 'UNKNOWN'
  assert row['n']==n and rat(row['ratio_26_over_47_lower'])==lower and rat(row['ratio_26_over_47_upper'])==upper and row['prediction']==verdict;passed.append(verdict=='PASS')
 assert claimed['specification_prediction_all']==(all(passed) if passed else None) and claimed['nonuniform_French_replication']=='NOT_READY_WITHIN_READ_SCOPE_FULL_VECTOR_NOT_LOCATED' and claimed['conditional_uniform_model_only'] is True and claimed['original_scientific_gates_unchanged'] is True
 return True
