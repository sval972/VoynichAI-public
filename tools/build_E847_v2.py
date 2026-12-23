"""Preserve source-free failed v1; additive safe metadata comparison edition."""
from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parents[1];folder=R/'results/E847/source_free_failure_v1/code';folder.mkdir(parents=True,exist_ok=False);saved={}
for p in sorted((R/'tools').glob('*E847*.py')):
 b=p.read_bytes();(folder/p.name).open('xb').write(b);saved[p.relative_to(R).as_posix()]=hashlib.sha256(b).hexdigest()
def create(old,new,changes):
 text=(R/'tools'/old).read_text(encoding='utf8')
 for a,b in changes:
  assert a in text,(old,a);text=text.replace(a,b)
 with (R/'tools'/new).open('xb') as f:f.write(text.encode('utf8'))
create('E847_reference.py','E847_reference_v2.py', [('def agrees(a,b):','def _agrees_strict(a,b):'),('def observation(v,row):',"def agrees(a,b):\n try:return _agrees_strict(a,b)\n except (KeyError,TypeError,ValueError,ArithmeticError):return False\n\ndef observation(v,row):")])
create('run_E847.py','run_E847_v2.py',[('from tools.E847_reference import','from tools.E847_reference_v2 import')])
create('E847_verify.py','E847_verify_v2.py',[('from tools.E847_reference import','from tools.E847_reference_v2 import')])
create('next_E847_view.py','next_E847_view_v2.py',[('from tools.E847_verify import','from tools.E847_verify_v2 import')])
create('audit_E847.py','audit_E847_v2.py',[('from tools.E847_verify import','from tools.E847_verify_v2 import'),('from tools.E847_reference import','from tools.E847_reference_v2 import'),("'E847_qualification_v1'","'E847_qualification_v2'")])
create('run_E847_final.py','run_E847_final_v2.py',[('tools/audit_E847.py','tools/audit_E847_v2.py')])
create('E847_preflight.py','E847_preflight_v2.py',[('tools/qualify_E847.py','tools/qualify_E847_v2.py')])
create('qualify_E847.py','qualify_E847_v2.py',[('E847_reference as q','E847_reference_v2 as q'),('from tools.E847_verify import','from tools.E847_verify_v2 import'),('from tools.E847_preflight import','from tools.E847_preflight_v2 import'),('from tools.run_E847 import','from tools.run_E847_v2 import'),("OUT=io.BASE+'/qualification'","OUT=io.BASE+'/qualification/v2'"),("root=OUT+'/record_'+label","root=io.BASE+'/qualification/record_v2_'+label"),("io.BASE+'/qualification.json'","io.BASE+'/qualification_v2.json'"),('tools/qualify_E847.py','tools/qualify_E847_v2.py')])
with (R/'data/metadata/E847_source_free_failure_v1.json').open('x',encoding='utf8') as f:json.dump(dict(original_code_sha256=saved,original_qualification_guard='E847_qualification_v1',cause='malformed synthetic producer geometry lacked page_count; comparator raised KeyError instead of NOT_READY',additive_v2='safe comparison rejects malformed dictionaries; same geometry tolerance/pixel rules, no scientific setting change',real_source_geometry_render_views_not_started=True),f,indent=2);f.write('\n')
