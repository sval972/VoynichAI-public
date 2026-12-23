from pathlib import Path
import sys,json,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
folder=R/'results/E995/v1/prebuild/release_dependency_amendment';folder.mkdir(exist_ok=False)
for path in ['tools/freeze_E995.py','data/metadata/E995_stage_manifest.json']:(folder/Path(path).name).open('xb').write((R/path).read_bytes())
p=R/'tools/freeze_E995.py';s=p.read_text();s=s.replace("'tools/E991_records_B.py'","'tools/E991_input_B.py'").replace("'tools/E689_shape_A.py','tools/E689_shape_B.py'","'tools/E660_independent_powers.py','src/statistics/carry_copy_shapes.py'")
assert s!=p.read_text();ast.parse(s);p.write_bytes(s.encode())
m=read('data/metadata/E995_stage_manifest.json');row=next(v for v in m['stages']if v['phase']=='freeze');row['script_sha256']=sha('tools/freeze_E995.py');(R/'data/metadata/E995_stage_manifest.json').write_bytes((json.dumps(m,ensure_ascii=True,indent=2)+'\n').encode())
write('data/metadata/E995_release_dependency_amendment.json',dict(utc=now(),reason='Pre-freeze review found three guessed nonexistent dependency names; replace with observed imports, without scientific code or already dispatched row changes',original_freeze_script=folder.relative_to(R).as_posix()+'/freeze_E995.py',original_manifest=folder.relative_to(R).as_posix()+'/E995_stage_manifest.json',current_freeze_SHA256=sha('tools/freeze_E995.py'),current_manifest_SHA256=sha('data/metadata/E995_stage_manifest.json'),before_any_freeze_or_actual_native_resource_decoding=True,scientific_qualification_running_on_unchanged_scientific_code=True))
print('E995 prospective freeze dependency inventory corrected; original script and manifest retained.')
