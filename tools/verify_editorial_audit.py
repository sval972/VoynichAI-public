from pathlib import Path
from datetime import datetime,timezone
import sys,hashlib,xml.etree.ElementTree as E
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
out=Path('results/E114/v1');reg=load('data/metadata/E114_preregistration.json');assert sha(reg['protocol'])==reg['sha256']
for p,h in reg['inputs'].items():assert sha(p)==h
rows=load((out/'downloads.json').as_posix());assert len(rows)==2<=reg['limits']['http_attempts'];total=0
for r in rows:
 if 'bytes' in r:assert sha(r['path'])==r['sha256'] and Path(r['path']).stat().st_size==r['bytes']<=reg['limits']['per_file_bytes'];total+=r['bytes']
assert total==5941<=reg['limits']['total_bytes'];assert rows[0]['status']==200 and 'getaddrinfo' in rows[1]['error']
a=load((out/'about_reading.json').as_posix());root=E.parse(a['source']).getroot();etparts=[t.strip() for t in root.itertext() if t.strip()];assert a['text_parts']==etparts
for r in load((out/'anchors.json').as_posix()):
 v=load(r['path'])
 for k in r['selector']:v=v[k]
 assert hashlib.sha256(v.encode()).hexdigest()==r['text_sha256']
w=load((out/'web_searches.json').as_posix());assert len(w['queries'])==6<=reg['limits']['search_queries']
d=load((out/'decision.json').as_posix());assert d['acquisition_closed'] and d['main_holdout_used'] is False and d['historical_pristine_control_ready'] is False
recovery=load('logs/integrity_audit_2026_10_01/recovery.json');assert recovery['status']=='pass' and len(recovery['recovered'])==4
for r in recovery['recovered']:assert sha(r['backup'])==r['actual'] and sha(r['path'])==r['expected']
prior=prior_checks();dump(out/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),http_attempts=2,downloaded_bytes=5941,search_queries=6,anchors=2,prior_unique_hash_checks=len(prior),main_holdout_used=False,limits='Absence of located documentation is a bounded search result, not proof no documentation exists.'));print(load((out/'validation.json').as_posix()))
