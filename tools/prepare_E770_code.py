"""Derive scoped orchestration from frozen E769, preserving all original files."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,ast
root=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256((root/p).read_bytes()).hexdigest()
old=json.loads((root/'data/metadata/E769_code_freeze.json').read_text())['bindings']
names=['render_E769_pages.py','audit_E769_render.py','run_E769_render_audit.py','freeze_E769_code.py']
inputs={};outputs={}
for name in names:
    path='tools/'+name;assert sha(path)==old[path];inputs[path]=sha(path)
    code=(root/path).read_text().replace('E769','E770').replace('[1,2]','list(range(3,13))')
    code=code.replace("'-f','1','-l','2'","'-f','3','-l','12'")
    code=code.replace("len(result['files'])==2","len(result['files'])==10").replace('rendered=2','rendered=10').replace('files=2','files=10')
    code=code.replace('Frozen two-page local render','Frozen ten-page local render')
    if name=='freeze_E769_code.py':
        needle="'data/metadata/E770_preregistration.json','tools/run_with_storage_base_guard_v4.py']"
        assert code.count(needle)==1
        code=code.replace(needle,"'data/metadata/E770_preregistration.json','tools/run_with_storage_base_guard_v4.py',\n    'tools/prepare_E770_code.py','data/metadata/E770_code_derivation.json']")
    new='tools/'+name.replace('E769','E770');ast.parse(code,filename=new)
    with (root/new).open('x',encoding='utf-8') as f:f.write(code)
    outputs[new]=sha(new)
r=dict(utc=datetime.now(timezone.utc).isoformat(),before_new_pixels=True,source_bindings=inputs,output_bindings=outputs,
    generator_sha256=sha('tools/prepare_E770_code.py'),changes=['Exclusive E770 namespace','Fixed interval3–12/count10','Bind derivation record/generator'],
    inherited_runtime_isolation_and_deadlines_unchanged=True,new_imaging_or_numerical_model=False)
with (root/'data/metadata/E770_code_derivation.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(dict(status='DERIVED_AND_AST_PASS',files=len(outputs),before_pixels=True)))
