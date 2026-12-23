from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,write,sha,now
g=read('logs/storage_resume_2026_10_03/E868_library_qualification_v1_guard.json');assert g['worker_returncode']==1 and not g['storage_events'] and not g['stop_reason'];assert not (R/'results/E868/v1/qualification_libraries.json').exists() and not (R/'results/E868/v1/run').exists()
root='results/E868/v1/library_failure_v1';(R/root).mkdir();rows=[]
paths=['tools/qualify_E868_libraries.py','tools/E868_library_worker.py','tools/E868_tooling.py','logs/storage_resume_2026_10_03/E868_library_qualification_v1.log','logs/storage_resume_2026_10_03/E868_library_qualification_v1_guard.json']+[p.relative_to(R).as_posix() for p in (R/'results/E868/v1/qualification/libraries').rglob('*') if p.is_file()]
for i,p in enumerate(paths):
 dest=root+'/'+str(i).zfill(3)+'_'+Path(p).name+'.preserved_bytes';(R/dest).open('xb').write((R/p).read_bytes());rows.append(dict(original=p,original_SHA256=sha(p),preserved=dest,preserved_SHA256=sha(dest)))
text=(R/'logs/storage_resume_2026_10_03/E868_library_qualification_v1.log').read_text(encoding='utf8');assert 'explicit_override_implementation_version' in text and "'INVALID', False" in text
write('data/metadata/E868_library_source_free_failure_v1.json',dict(utc=now(),before_actual_source_requirements=True,original_guard_returncode=1,original_qualification_result_absent=True,preserved=rows,cause='Manual fixture expectedFalse for empty implementation_version, but packaging24.2 rejects the invalid version comparison while26.3 returnsFalse; not parser-equivalence proof.',actual_target_implementation_version='3.12.14',target_environment_and_real_protocol_unchanged=True,new_v2_fixture='Use explicitly valid nonmatching0.0 for version-valued environment keys, SYNTHETIC for other nonempty keys; preserve the invalid-empty disagreement.',no_actual_P0_partial_added=True,total_original_P0_partial_scopes=12));print(json.dumps(dict(status='PRESERVED_SOURCE_FREE_PARSER_DIFFERENCE',files=len(rows))))
