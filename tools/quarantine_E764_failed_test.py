from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
root=Path(__file__).resolve().parents[1]
old='tests/test_wattenbach_literal_routes.py';new='logs/E764_failed_v1_test_snapshot.py'
a=(root/old).resolve();b=(root/new).resolve();assert a.is_relative_to(root) and b.is_relative_to(root) and not b.exists()
q=json.loads((root/'results/E764/v1/scientific_qualification.json').read_text());h=hashlib.sha256(a.read_bytes()).hexdigest();assert h==q['bindings'][old]
a.rename(b);assert hashlib.sha256(b.read_bytes()).hexdigest()==h
r=dict(utc=datetime.now(timezone.utc).isoformat(),before_GET=True,reason='Preserve failed v1 test without importing its deliberately preserved syntax-failure module during future test discovery',
 old_path=old,preserved_path=new,sha256=h,contents_changed=False,active_tests='tests/test_wattenbach_literal_routes_v2.py',old_qualification_receipt_unchanged=True)
with (root/'logs/E764_failed_test_quarantine.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(r))
