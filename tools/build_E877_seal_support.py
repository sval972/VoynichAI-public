from pathlib import Path
import sys,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import write,sha,now
src='tools/research_checkpoint_helpers_scoped_v4.py';dst='tools/research_checkpoint_helpers_scoped_v5.py';s=(R/src).read_text(encoding='utf8').replace('research_checkpoint_helpers_scoped_v4.py','research_checkpoint_helpers_scoped_v5.py')
old='    # Verify all selected paths and all destination absence before mutating live indices.'
assert s.count(old)==1;s=s.replace(old,"    local_generated_cache_paths=sorted({p for p in paths if p.endswith(('.pyc','.pyo'))})\n    paths=[p for p in paths if p not in local_generated_cache_paths]\n"+old)
old="tracked_artifact_paths=paths,scope=scope,";assert s.count(old)==1;s=s.replace(old,"tracked_artifact_paths=paths,local_generated_cache_paths_not_tracked=local_generated_cache_paths,generated_cache_exclusion_is_not_clone_availability=True,scope=scope,")
ast.parse(s);(R/dst).open('x',encoding='utf8').write(s)
write('data/metadata/E877_seal_support_manifest.json',dict(utc=now(),source=src,source_SHA256=sha(src),destination=dst,destination_SHA256=sha(dst),change='Only generated .pyc/.pyo excluded from nominal tracked artifact list and explicitly recorded as local; caller must archive scientifically required exact synthetic fixture bytes separately. Prior helpers/seals untouched.'))
print(json.dumps(dict(status='CREATED',helper=dst)))
