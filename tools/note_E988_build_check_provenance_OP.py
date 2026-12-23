from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
v1=read('logs/storage_resume_2026_10_03/OP_E988_build_v1_guard.json');v2=read('logs/storage_resume_2026_10_03/OP_E988_build_v2_guard.json');p='data/metadata/E988_build_check.json';b=read(p)
assert v1['worker_returncode']!=0 and v2['worker_returncode']==0 and v1['finished_utc']<v2['started_utc']<=b['utc']<=v2['finished_utc']
write('data/metadata/E988_build_check_provenance_note.json',dict(utc=now(),original_failed_build='OP_E988_build_v1',original_failed_build_guard_SHA256=sha('logs/storage_resume_2026_10_03/OP_E988_build_v1_guard.json'),initial_ABSENT_flag_in_prebuild_note_means_at_failed_return=True,current_build_check=p,current_build_check_SHA256=sha(p),current_build_check_produced_by='OP_E988_build_v2',shared_planned_output_path_created_only_by_separate_successful_v2=True,original_failed_stage_not_reclassified_or_rerun=True,no_scientific_result_or_source_computation_changed=True))
print('E988 build-check ownership clarified: absent at failed v1 return; present from separate successful v2 only.')
