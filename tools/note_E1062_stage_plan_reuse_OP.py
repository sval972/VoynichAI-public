from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
m=read('results/E1062/report_artifact_manifest.json')
for p,h in m['hashes'].items():assert sha(p)==h,p
paths=['tmp/E1062_closure_pathspec.bin','tmp/E1062_checkpoint_suffix_pathspec.bin']
for p in paths:assert(R/p).is_file()and(R/p).read_bytes().endswith(b'\0')
write('data/metadata/E1062_staging_repeat_note.json',dict(utc=now(),stage='REPEATED_OPERATIONAL_STAGE_PLANNER',error='FileExistsError_existing_exclusive_pathspec',source_experiment_unchanged=True,original_plans_reused_not_replaced={p:sha(p)for p in paths},all_frozen_report_hashes_rechecked=True,scientific_reruns=0,new_source_or_result_views=0,no_new_original_partial=True))
print('E1062 original exclusive staging plans preserved/reused; frozen report bindings unchanged.')
