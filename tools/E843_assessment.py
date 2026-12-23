"""Exact rational comparisons of serialized independent enclosures."""
from decimal import Decimal as D
from fractions import Fraction as F
from tools.E843_contract import rounding_interval
METRICS=('event_probability','single_window_any_letter_probability','single_window_specified_letter_probability','expected_window_count','approximation_probability','poisson_probability')
def f(text):return F(D(text))
def rational(value):return {'numerator':str(value.numerator),'denominator':str(value.denominator)}
def assess(points,bounds,reg):
 grid=[(m,reg['run_length'],n) for m in reg['alphabet_sizes'] for n in reg['stream_lengths']];assert len(points)==len(bounds)==reg['expected_cells']==len(grid)
 tol=f(reg['max_absolute_interval_width']);relative=f(reg['relative_error_tolerance']);cells=[];index={}
 for p,b,key in zip(points,bounds,grid):
  assert (p['m'],p['r'],p['n'])==(b['m'],b['r'],b['n'])==key and p['precision']==100 and b['reference_precision']==90 and p['windows']==b['windows']==max(key[2]-key[1]+1,0)
  checks={}
  for name in METRICS:
   lo=f(b[name]['lower']);hi=f(b[name]['upper']);value=f(p[name]);assert lo<=hi
   checks[name]=dict(point_inside=lo<=value<=hi,width_within_limit=hi-lo<=tol)
  hlo,hhi=f(b['event_probability']['lower']),f(b['event_probability']['upper']);alo,ahi=f(b['approximation_probability']['lower']),f(b['approximation_probability']['upper'])
  mass=abs(f(p['event_probability'])+f(p['safe_probability'])-1)<=F(1,10**90) and f(p['mass_balance_absolute_error'])<=F(1,10**90)
  qualified=mass and all(c['point_inside'] and c['width_within_limit'] for c in checks.values())
  error=max(F(0),ahi-hlo,hhi-alo)/hlo if hlo>0 else F(0) if alo==ahi==hlo==hhi==0 else None
  ratio={'lower':rational(alo/hhi),'upper':rational(ahi/hlo)} if hlo>0 else None
  row=dict(m=key[0],r=key[1],n=key[2],metric_checks=checks,mass_balance_within_limit=mass,qualified=qualified,relative_error_upper=rational(error) if error is not None else None,approximation_over_exact_interval=ratio,approximation_not_below_exact_within_precision=ahi+tol>=hlo,within_relative_tolerance=error is not None and error<=relative,within_factor10=ratio is not None and alo/hhi>=F(1,10) and ahi/hlo<=10)
  cells.append(row);index[key]=b
 table=[]
 for item in reg['published_table13']:
  b=index[(26,8,item['n'])]['approximation_probability'];lo,hi=f(b['lower']),f(b['upper']);low,high=map(F,rounding_interval(item['printed']))
  status='COMPATIBLE_WITH_DECLARED_ROUNDING' if low<=lo<=hi<=high else 'INCOMPATIBLE_WITH_DECLARED_ROUNDING' if hi<low or lo>high else 'UNKNOWN_BOUNDARY'
  table.append(dict(n=item['n'],printed=item['printed'],status=status,compares_paper_approximation_not_exact_overlap=True))
 specifications=[]
 for n in reg['stream_lengths']:
  if (26,8,n) in index and (47,8,n) in index:
   a=index[(26,8,n)]['event_probability'];b=index[(47,8,n)]['event_probability'];lo=f(a['lower'])/f(b['upper']);hi=f(a['upper'])/f(b['lower']);limit=f(reg['specification_ratio_prediction_lower'])
   specifications.append(dict(n=n,ratio_26_over_47_lower=rational(lo),ratio_26_over_47_upper=rational(hi),prediction='PASS' if lo>limit else 'FAIL' if hi<=limit else 'UNKNOWN'))
 ready=all(c['qualified'] for c in cells);within=ready and all(c['within_relative_tolerance'] for c in cells)
 return dict(P1='QUALIFIED_UNIFORM_RUN_MODEL_ONLY' if ready else 'CALCULATION_NOT_QUALIFIED',P2='APPROXIMATION_WITHIN_PREREGISTERED_TOLERANCE_ONLY' if within else 'FAIL_OR_UNKNOWN',P3='NO_NATIVE_LANGUAGE_OR_MECHANISM_INFERENCE',cells=cells,sign_prediction_all=all(c['approximation_not_below_exact_within_precision'] for c in cells),relative_tolerance_prediction_all=within,factor10_compatibility_all=ready and all(c['within_factor10'] for c in cells),published_rounding=table,published_rounding_prediction_all=all(x['status']=='COMPATIBLE_WITH_DECLARED_ROUNDING' for x in table) if table else None,specification_comparison=specifications,specification_prediction_all=all(x['prediction']=='PASS' for x in specifications) if specifications else None,nonuniform_French_replication='NOT_READY_WITHIN_READ_SCOPE_FULL_VECTOR_NOT_LOCATED',conditional_uniform_model_only=True,original_scientific_gates_unchanged=True)
