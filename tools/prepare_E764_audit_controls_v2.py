from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib,importlib.util
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from tools.E764_independent_policy import inspect_record
from src.corpus.wattenbach_literal_routes_v2 import admit_record
spec=importlib.util.spec_from_file_location('fixture',root/'tests/test_wattenbach_literal_routes_v2.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
body=m.fixture(f'<a href="{m.PDF}">PDF</a>');a=inspect_record(body,'utf-8',m.META);b=admit_record(body,'utf-8',m.META)
assert a['identity']==b['identity_qualified'] and a['lead']!=b['PDF_lead'] and a['lead']==json.loads(json.dumps(b['PDF_lead']))
old='tools/qualify_E764_audit_controls.py';s=(root/old).read_text();assert s.count("a['lead']==b['PDF_lead']")==1
s=s.replace("a['lead']==b['PDF_lead']","a['lead']==json.loads(json.dumps(b['PDF_lead']))").replace('tools/qualify_E764_audit_controls.py','tools/qualify_E764_audit_controls_v2.py').replace("'independent_control_qualification.json'","'independent_control_qualification_v2.json'")
with (root/'tools/qualify_E764_audit_controls_v2.py').open('x',encoding='utf-8') as f:f.write(s)
r=dict(utc=datetime.now(timezone.utc).isoformat(),before_GET=True,failed_qualifier=old,failed_sha256=hashlib.sha256((root/old).read_bytes()).hexdigest(),
 cause='Producer in-memory HTML attrs are tuples; independent reference uses JSON-visible lists. Exact JSON records agree.',
 correction='Qualification compares the serialized representation used by actual receipts; no identity/route predicate changed',
 original_failed_code_and_guard_preserved=True,real_source_reads=0)
with (root/'logs/E764_audit_controls_v1_failure.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(r))
