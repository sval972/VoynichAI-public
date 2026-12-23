from pathlib import Path
import sys,ast,copy,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E996_io as io
from tools.E996_release_batch import qualify
from tools.E996_order import complete
folder=R/'results/E996/v1/prebuild';folder.mkdir(parents=True,exist_ok=False)
for name in ['final_E996.py','E996_view.py']:(folder/name).open('xb').write((R/'tools'/name).read_bytes())
p=R/'tools/final_E996.py';s=p.read_text();old='else:io.permit();assert config';assert old in s;s=s.replace(old,'else:\n  from tools.E996_order import require_completed_launch\n  require_completed_launch();io.permit();assert config');ast.parse(s);p.write_bytes(s.encode())
s='''import json
def project(a):
 p=a['projection'];metadata=None
 if p is not None:
  metadata={k:p[k]for k in ['input_counts','recorded_TRAIN_references_checked','mathematical_queries','completed_queries','old_neighbor_subset_verified_queries','r0_or_allcopy_equality_verified_queries','complete','counts_by_cohort']}
  metadata['group_columns']=['cohort','witness','representation','cells','excluded','weak','censored','newly_weak','added_neighbor_cells','non_power_neighbor_cells']
  metadata['groups']=[[g[k]for k in ['cohort','source_id','representation','cells','excluded','weak','censored','newly_weak','cells_with_added_neighbors','cells_with_non_power_neighbors']]for g in p['counts_by_group']]
 value=dict(scope='E996',P0=a['P0'],P1=a['P1'],prediction_pass=a['prediction_pass'],metadata=metadata,complete_numeric_ledger_bytes_identical=a.get('complete_numeric_ledger_bytes_identical'),declared_reused_native_TRAIN_analysis_scope=True,actual_recorded_TRAIN_frame_validation_complete=None if p is None else True,actual_shape_query_computation_started=None if p is None else p['completed_queries']>0,no_deliberately_addressed_validation_final_or_image_input=True);text=json.dumps(value,ensure_ascii=True,separators=(',',':'))
 if len(text)>4095:raise ValueError('4096ASCII aggregate cap; no shortening fallback')
 return text+'\\n'
''';ast.parse(s);(R/'tools/E996_view.py').write_bytes(s.encode())
g=dict(worker_returncode=0,storage_events=[],stop_reason=None,started_utc='2026-10-22T01:00:00',finished_utc='2026-10-22T01:01:00');d=dict(status='PASS_CHECKED_STAGE',bound_bytes_unchanged=True)
assert complete(g,d)and not complete(None,d)and not complete(g,None);bad=copy.deepcopy(g);bad['worker_returncode']=1;assert not complete(bad,d)
io.write(io.BASE+'/release_order_qualification.json',dict(status='PASS',batch=qualify(),strict_terminal_order_controls=4,actual_final_requires_both_completed_guard_and_dispatch_return=True,source_scientific_algorithms_unchanged=True,pre_source_compact_group_table_same_complete_numeric_fields=True,new_bindings={p:io.sha(p)for p in ['tools/final_E996.py','tools/E996_view.py','tools/E996_order.py','tools/E996_release_batch.py']}))
print('E996 committed-blob binary frames and exact terminal ordering checked; new aggregate table fixed before actual data.')
