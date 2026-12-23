from tools.E992_records_A import inspect_problem as records
from tools.E992_aggregate_A import aggregate
def inspect_problem(spec,diagnostic):
 from tools import E992_io as io
 value=records(spec,diagnostic);summaries,pred=aggregate(io.local(diagnostic.removesuffix('_diagnostics.json')+'_ledger.jsonl.gz'))
 value['cost_compatibility_prediction']=value['prediction_pass'];value['cost_compatibility_P1']=value['P1'];value['boundary_by_class']=summaries;value['prediction_pass']=pred;value['P1']='OPTIONAL_EDITORIAL_SPAN_ENDPOINTS_OBSERVED'if pred is False else'ALL_CHANGED_SPAN_ENDPOINTS_FORCED_ONLY'if pred is True else'BOUNDARY_NECESSITY_CENSORED_OR_NO_SUPPORT';return value
