import json
def project(a):
 p=a['projection'];metadata=None
 if p is not None:
  metadata={k:p[k]for k in ['input_counts','recorded_TRAIN_references_checked','mathematical_queries','completed_queries','old_neighbor_subset_verified_queries','r0_or_allcopy_equality_verified_queries','complete','counts_by_cohort']}
  metadata['group_columns']=['cohort','witness','representation','cells','excluded','weak','censored','newly_weak','added_neighbor_cells','non_power_neighbor_cells']
  metadata['groups']=[[g[k]for k in ['cohort','source_id','representation','cells','excluded','weak','censored','newly_weak','cells_with_added_neighbors','cells_with_non_power_neighbors']]for g in p['counts_by_group']]
 value=dict(scope='E996',P0=a['P0'],P1=a['P1'],prediction_pass=a['prediction_pass'],metadata=metadata,complete_numeric_ledger_bytes_identical=a.get('complete_numeric_ledger_bytes_identical'),declared_reused_native_TRAIN_analysis_scope=True,actual_recorded_TRAIN_frame_validation_complete=None if p is None else True,actual_shape_query_computation_started=None if p is None else p['completed_queries']>0,no_deliberately_addressed_validation_final_or_image_input=True);text=json.dumps(value,ensure_ascii=True,separators=(',',':'))
 if len(text)>4095:raise ValueError('4096ASCII aggregate cap; no shortening fallback')
 return text+'\n'
