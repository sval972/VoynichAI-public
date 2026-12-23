"""Display-only summary of the already independently verified frozen results."""
from pathlib import Path
import sys,json
from decimal import Decimal as D,localcontext
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E843_io as io
a=io.read(io.BASE+'/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE' and a['independent_cells_reconstructed']==14
for p,h in a['bindings'].items():assert io.sha(p)==h,p
v=a['assessment'];rows=io.read(io.BASE+'/run/producer/complete.json')['rows']
def display_fraction(x):
 with localcontext() as ctx:ctx.prec=24;return str(D(x['numerator'])/D(x['denominator']))
with localcontext() as ctx:
 ctx.prec=24
 error_by_m={str(m):max(D(display_fraction(c['relative_error_upper']))*100 for c in v['cells'] if c['m']==m) for m in [26,47]}
 spec_lo=min(D(display_fraction(x['ratio_26_over_47_lower'])) for x in v['specification_comparison']);spec_hi=max(D(display_fraction(x['ratio_26_over_47_upper'])) for x in v['specification_comparison'])
out=dict(utc=io.now(),independent_audit_sha256=io.sha(io.BASE+'/independent_audit.json'),display_only=True,display_precision=24,authoritative_bounds_are_original_rational_certificates=True,maximum_relative_error_percent_approximate_display={k:str(x) for k,x in error_by_m.items()},specification_ratio_range_approximate_display=[str(spec_lo),str(spec_hi)],all_source_predictions=dict(sign=v['sign_prediction_all'],relative_10percent=v['relative_tolerance_prediction_all'],factor10=v['factor10_compatibility_all'],six_rounding=v['published_rounding_prediction_all'],specification_ratio_gt10=v['specification_prediction_all']),rows=[dict(m=x['m'],n=x['n'],exact_model_point=x['event_probability'],paper_approximation=x['approximation_probability'],expected_matching_windows=x['expected_window_count']) for x in rows],nonuniform_replication=v['nonuniform_French_replication'],no_native_probability_or_language_claim=True)
io.write(io.BASE+'/presentation_summary.json',out);print(json.dumps({k:out[k] for k in ['maximum_relative_error_percent_approximate_display','specification_ratio_range_approximate_display','all_source_predictions','nonuniform_replication']}))
for n in [8,20,100,1000,10000,40000,50000]:
 row=[x for x in rows if x['n']==n]
 print(n,*[format(D(x['event_probability']),'.9E') for x in row])
