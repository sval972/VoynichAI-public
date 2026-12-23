"""Only scoped range/count derivation of qualified E774 render/check policy."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,ast
R=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
old=json.loads((R/'data/metadata/E774_code_freeze.json').read_text())['bindings'];inputs={};outputs={}
for name in ['render_E774_pages.py','audit_E774_render.py','run_E774_render_audit.py','freeze_E774_code.py']:
    src='tools/'+name;assert sha(src)==old[src];inputs[src]=sha(src)
    code=(R/src).read_text().replace('E774','E775').replace('range(11,27)','range(120,133)')
    if name=='render_E774_pages.py':
        a="'-f','11','-l','26'";assert code.count(a)==1;code=code.replace(a,"'-f','120','-l','132'")
        code=code.replace("len(result['files'])==16","len(result['files'])==13").replace('rendered=16','rendered=13').replace('sixteen-page','thirteen-page')
    if name=='audit_E774_render.py':
        a="['-f','11','-l','26','-r','144','-png']";assert code.count(a)==1;code=code.replace(a,"['-f','120','-l','132','-r','144','-png']").replace('files=16','files=13')
    dst=src.replace('E774','E775');ast.parse(code,filename=dst)
    with (R/dst).open('x',encoding='utf-8') as f:f.write(code)
    outputs[dst]=sha(dst)
v=dict(utc=datetime.now(timezone.utc).isoformat(),before_pixels=True,source_bindings=inputs,output_bindings=outputs,generator_sha256=sha('tools/prepare_E775_code.py'),changes=['Only E775 namespace/fixed range120–132/count13','No renderer/parser/PNGgeometry/imaging model/OCR change'],old_sources_unchanged=True)
with (R/'data/metadata/E775_code_derivation.json').open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
print(json.dumps(dict(files=4,AST_pass=True,before_pixels=True)))
