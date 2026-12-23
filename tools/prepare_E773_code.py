"""Derive fixed first-ten-page orchestration; no image model or OCR change."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,ast
R=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
old=json.loads((R/'data/metadata/E770_code_freeze.json').read_text())['bindings'];inputs={};outputs={}
for name in ['render_E770_pages.py','audit_E770_render.py','run_E770_render_audit.py','freeze_E770_code.py']:
    src='tools/'+name;assert sha(src)==old[src];inputs[src]=sha(src)
    code=(R/src).read_text().replace('E770','E773').replace('range(3,13)','range(1,11)')
    if name=='render_E770_pages.py':
        a="'-f','3','-l','12'";assert code.count(a)==1;code=code.replace(a,"'-f','1','-l','10'")
    if name=='audit_E770_render.py':
        a="['-f','3','-l','12','-r','144','-png']";assert code.count(a)==1;code=code.replace(a,"['-f','1','-l','10','-r','144','-png']")
        code=code.replace(':02d',':03d').replace('len(reader.pages)==19','len(reader.pages)==392').replace('pagecount=19','pagecount=392')
    dst=src.replace('E770','E773');ast.parse(code,filename=dst)
    with (R/dst).open('x',encoding='utf-8') as f:f.write(code)
    outputs[dst]=sha(dst)
v=dict(utc=datetime.now(timezone.utc).isoformat(),before_pixels=True,source_bindings=inputs,output_bindings=outputs,generator_sha256=sha('tools/prepare_E773_code.py'),changes=['Only scoped E773 namespace and fixed range1–10','Independent checker expects392container pages and Poppler3digit page filenames','No numerical image algorithm or OCR introduced'],old_sources_unchanged=True)
with (R/'data/metadata/E773_code_derivation.json').open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
print(json.dumps(dict(files=4,AST_pass=True,before_pixels=True)))
