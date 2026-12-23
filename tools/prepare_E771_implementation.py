"""Only namespace derivation of qualified E767 orchestration; source gate unchanged."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,ast
R=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
f=json.loads((R/'data/metadata/E767_code_freeze.json').read_text())['bindings'];inputs={};outputs={}
for name in ['run_E767_pipeline.py','audit_E767_entity.py','audit_E767_final.py','qualify_E767_code.py','freeze_E767_code.py']:
    old='tools/'+name;assert sha(old)==f[old];inputs[old]=sha(old)
    code=(R/old).read_text().replace('E767','E771');new=old.replace('E767','E771');ast.parse(code,filename=new)
    with (R/new).open('x',encoding='utf-8') as h:h.write(code)
    outputs[new]=sha(new)
v=dict(utc=datetime.now(timezone.utc).isoformat(),before_GET=True,source_bindings=inputs,output_bindings=outputs,generator_sha256=sha('tools/prepare_E771_implementation.py'),changes=['Only E767 to E771 namespace; target comes from new frozen source substring'],gate_and_HTTP_retention_and_parser_policy_unchanged=True)
with (R/'data/metadata/E771_code_derivation.json').open('x',encoding='utf-8') as h:json.dump(v,h,indent=2);h.write('\n')
print(json.dumps(dict(files=5,AST_pass=True,namespace_only=True)))
