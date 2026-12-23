from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
path='tools/E995_driver.py';before=sha(path);assert read('data/metadata/E995_code_preparation.json')['new_template_bindings'][path]==before;archive='results/E995/v1/prebuild/E995_driver_initial_disclosure.py';(R/archive).parent.mkdir(parents=True,exist_ok=False);raw=(R/path).read_bytes();(R/archive).open('xb').write(raw)
text=raw.decode();old="('fresh_reused_native_TRAIN_body_and_shape_analysis',True)";assert text.count(old)==1;text=text.replace(old,"('declared_reused_native_TRAIN_analysis_scope',True),('actual_recorded_TRAIN_frame_validation_complete',None if p is None else True),('actual_shape_query_computation_started',None if p is None else p['completed_queries']>0)");ast.parse(text);(R/path).write_bytes(text.encode())
write('data/metadata/E995_development_disclosure_refinement.json',dict(utc=now(),initial_generated_driver_SHA256=before,initial_driver_archive=archive,archive_SHA256=sha(archive),current_driver_SHA256=sha(path),intent_separate_from_observed_frame_or_computation=True,unassessed_common_projection_not_false_zero_body_or_statistics_claim=True,before_any_actual_native_resource_cache_decoding=True,before_stage_manifest_or_code_freeze=True,no_math_or_scientific_predicate_change=True))
print('E995 pre-freeze disclosure refined: declared scope separate from established frame/statistics; initial generated code retained.')
