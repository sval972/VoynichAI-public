from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,ast
R=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
f=json.loads((R/'data/metadata/E771_code_freeze.json').read_text())['bindings'];inputs={};outputs={}
for name in ['run_E771_pipeline.py','audit_E771_entity.py','audit_E771_final.py','qualify_E771_code.py','freeze_E771_code.py']:
    old='tools/'+name;assert sha(old)==f[old];inputs[old]=sha(old);new=old.replace('E771','E772');code=(R/old).read_text().replace('E771','E772');ast.parse(code,filename=new)
    with (R/new).open('x',encoding='utf-8') as h:h.write(code)
    outputs[new]=sha(new)
v=dict(utc=datetime.now(timezone.utc).isoformat(),before_GET=True,source_bindings=inputs,output_bindings=outputs,generator_sha256=sha('tools/prepare_E772_implementation.py'),changes=['E771 to E772 namespace only; execution permission differs outside script under preregistered approval gate'],gate_retention_parser_policy_unchanged=True)
with (R/'data/metadata/E772_code_derivation.json').open('x',encoding='utf-8') as h:json.dump(v,h,indent=2);h.write('\n')
print(json.dumps(dict(files=5,AST_pass=True,namespace_only=True)))
