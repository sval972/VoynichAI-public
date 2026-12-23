"""Scoped E773 rendering/checking reuse, fixed sixteen-page context range."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,ast
R=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
old=json.loads((R/'data/metadata/E773_code_freeze.json').read_text())['bindings'];inputs={};outputs={}
for name in ['render_E773_pages.py','audit_E773_render.py','run_E773_render_audit.py','freeze_E773_code.py']:
    src='tools/'+name;assert sha(src)==old[src];inputs[src]=sha(src)
    code=(R/src).read_text().replace('E773','E774').replace('range(1,11)','range(11,27)')
    if name=='render_E773_pages.py':
        a="'-f','1','-l','10'";assert code.count(a)==1;code=code.replace(a,"'-f','11','-l','26'")
        code=code.replace("len(result['files'])==10","len(result['files'])==16").replace('rendered=10','rendered=16').replace('ten-page','sixteen-page')
    if name=='audit_E773_render.py':
        a="['-f','1','-l','10','-r','144','-png']";assert code.count(a)==1;code=code.replace(a,"['-f','11','-l','26','-r','144','-png']").replace('files=10','files=16')
    dst=src.replace('E773','E774');ast.parse(code,filename=dst)
    with (R/dst).open('x',encoding='utf-8') as f:f.write(code)
    outputs[dst]=sha(dst)
v=dict(utc=datetime.now(timezone.utc).isoformat(),before_pixels=True,source_bindings=inputs,output_bindings=outputs,generator_sha256=sha('tools/prepare_E774_code.py'),changes=['Only E774 namespace/fixed range11–26/count16','Renderer/parser/PNG geometry policy unchanged, no image-analysis model/OCR'],old_sources_unchanged=True)
with (R/'data/metadata/E774_code_derivation.json').open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
print(json.dumps(dict(files=4,AST_pass=True,before_pixels=True)))
