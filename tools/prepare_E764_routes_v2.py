from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
root=Path(__file__).resolve().parents[1]
old='src/corpus/wattenbach_literal_routes.py';s=(root/old).read_text();assert s.count('u.port or443')==1
with (root/'src/corpus/wattenbach_literal_routes_v2.py').open('x',encoding='utf-8') as f:f.write(s.replace('u.port or443','u.port or 443'))
test=(root/'tests/test_wattenbach_literal_routes.py').read_text().replace('from src.corpus.wattenbach_literal_routes import','from src.corpus.wattenbach_literal_routes_v2 import')
with (root/'tests/test_wattenbach_literal_routes_v2.py').open('x',encoding='utf-8') as f:f.write(test)
q=(root/'tools/qualify_E764_routes.py').read_text()
q=q.replace("out.mkdir(parents=True,exist_ok=False)","assert out.is_dir()")
q=q.replace('test_wattenbach_literal_routes.py','test_wattenbach_literal_routes_v2.py').replace('src/corpus/wattenbach_literal_routes.py','src/corpus/wattenbach_literal_routes_v2.py').replace('tools/qualify_E764_routes.py','tools/qualify_E764_routes_v2.py').replace("'scientific_qualification.json'","'scientific_qualification_v2.json'")
with (root/'tools/qualify_E764_routes_v2.py').open('x',encoding='utf-8') as f:f.write(q)
r=dict(utc=datetime.now(timezone.utc).isoformat(),stage='Before any GET',v1_failure='SyntaxError: missing whitespace in u.port or443',
 v1_actual_tests_executed=0,v1_module_preserved=old,v1_sha256=hashlib.sha256((root/old).read_bytes()).hexdigest(),
 correction='New v2 module changes only operator whitespace; tests import v2 and write new qualification receipt',protocol_or_input_changed=False)
with (root/'logs/E764_qualification_v1_failure.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(r))
