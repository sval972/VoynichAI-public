from tools.E992_records_B import inspect_problem as records
from tools.E992_aggregate_B import aggregate
def inspect_problem(spec,diagnostic):
 from tools import E992_io as env
 projection=records(spec,diagnostic);summary,verdict=aggregate(env.local(diagnostic.removesuffix('_diagnostics.json')+'_ledger.jsonl.gz'))
 return {**projection,'cost_compatibility_prediction':projection['prediction_pass'],'cost_compatibility_P1':projection['P1'],'boundary_by_class':summary,'prediction_pass':verdict,'P1':'OPTIONAL_EDITORIAL_SPAN_ENDPOINTS_OBSERVED'if verdict is False else'ALL_CHANGED_SPAN_ENDPOINTS_FORCED_ONLY'if verdict is True else'BOUNDARY_NECESSITY_CENSORED_OR_NO_SUPPORT'}
