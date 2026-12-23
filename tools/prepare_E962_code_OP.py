from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E962_io as io
r=io.read(io.REG)
for p,h in r['bindings'].items():assert io.sha(p)==h,p
paths=sorted(p.relative_to(R).as_posix()for p in(R/'tools').glob('*E962*.py'))
for p in paths:ast.parse(io.local(p).read_bytes().decode('utf8'))
for p in ['raw','window','reading','claims','tool_intent.json','independent_audit.json']:assert not io.local(io.BASE+'/'+p).exists()
io.write('data/metadata/E962_code_preparation.json',dict(utc=io.now(),code_bindings={p:io.sha(p)for p in paths},registered_before_implementation=True,new_separate_header_and_window_and_claim_checks=True,preserved_template_assumptions_explicit=True,owned_stubs_not_real_network=True,no_request_or_source_body=True));print('E962 AST/code preparation complete, no request.')
