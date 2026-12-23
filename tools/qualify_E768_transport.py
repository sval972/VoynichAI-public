from pathlib import Path
from datetime import datetime,timezone
import sys,json,copy,ast,hashlib
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from tools.E768_transport_gate import transport_ready
from tools.E768_independent_entity_policy import entity_ready
base=dict(status=200,url='https://museum.example.org/record/',resolved_url='https://museum.example.org/record/',
    content_type='text/html',content_encoding=None,error=None,stream=dict(complete=True,eof_seen=True,termination='eof',
    exception=None,declared_length_matches=True,automatic_retry=False,unclassified_error_fragments_appended_to_entity=False))
cases=[('complete',base,True)]
for key,value in [('status',302),('status',403),('resolved_url','https://museum.example.org/other/'),('content_type','image/jpeg'),('content_encoding','gzip'),('error','failure')]:
    r=copy.deepcopy(base);r[key]=value;cases.append((key+str(value),r,False))
for key,value in [('complete',False),('eof_seen',False),('termination','byte_cap'),('exception','failed'),('declared_length_matches',False),('automatic_retry',True),('unclassified_error_fragments_appended_to_entity',True)]:
    r=copy.deepcopy(base);r['stream'][key]=value;cases.append((key,r,False))
r=copy.deepcopy(base);r['content_encoding']='identity';cases.append(('identity_encoding',r,True))
for name,r,expected in cases:assert transport_ready(r)==entity_ready(r)==expected,name
paths=['tools/E768_transport_gate.py','tools/E768_independent_entity_policy.py','tools/audit_E768_entity.py','tools/run_E768_pipeline.py','tools/audit_E768_final.py','tools/qualify_E768_transport.py','tools/freeze_E768_code.py']
for p in paths:ast.parse((root/p).read_text(),filename=p)
value=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',source_free_cases=len(cases),syntax_checked=len(paths),
    independent_predicate_checked=True,before_GET=True,bindings={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in paths})
with (root/'results/E768/v1/transport_qualification.json').open('x',encoding='utf-8') as f:json.dump(value,f,indent=2);f.write('\n')
print(json.dumps(dict(status='PASS',cases=len(cases),syntax_files=len(paths))))
