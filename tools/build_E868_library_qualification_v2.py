from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import write,sha,now,read
failure=read('data/metadata/E868_library_source_free_failure_v1.json');assert failure['target_environment_and_real_protocol_unchanged']
source='tools/qualify_E868_libraries.py';dest='tools/qualify_E868_libraries_v2.py';s=(R/source).read_text(encoding='utf8').replace("OUT=io.BASE+'/qualification/libraries'","OUT=io.BASE+'/qualification/libraries_v2'").replace("changed[key]='' if value!='' else 'SYNTHETIC'","changed[key]='0.0' if key in ['python_version','python_full_version','implementation_version','platform_release','platform_version'] else 'SYNTHETIC'").replace("io.BASE+'/qualification_libraries.json'","io.BASE+'/qualification_libraries_v2.json'")
assert s!=(R/source).read_text(encoding='utf8');(R/dest).open('xb').write((s.rstrip()+'\n').encode());write('data/metadata/E868_library_qualification_v2_adapter.json',dict(utc=now(),source=source,source_SHA256=sha(source),destination=dest,destination_SHA256=sha(dest),changes='additive outputpaths; valid nonmatching0.0 version-valued environment overrides/SYNTHETIC other keys; old invalid-empty fixture/failure preserved',no_actual_source_requirement_evaluation=True))
