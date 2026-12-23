from tools.E883_admission import evaluate
def diagnose(p,q,reg,inventory):
 original=evaluate(p,q,reg,inventory)
 gates=dict(unchanged_limited_runtime_gates=original['positive'],adapter_reference_valid=q['adapter_verification']['valid'],no_process_observations=p['process_observations']==[] and type(p['process_observation_overflow_count'])is int and p['process_observation_overflow_count']==0,no_reference_API_queries=q['adapter_verification']['API_query_calls']==0,no_target_reference=q['adapter_verification']['no_target_imports'])
 return dict(positive=all(gates.values()),adapter_gates=gates,original_runtime_evaluation=original,selected_module_rows=original['selected_module_rows'],unique_selected_module_paths=original['unique_selected_module_paths'],configured_compatibility_variant_not_unmodified_runtime=True)
