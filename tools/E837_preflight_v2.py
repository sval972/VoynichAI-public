"""Prospective actual registration and qualification receipts, not retroactive repair."""
from datetime import datetime
import json
def validate(reg,a,b):
 for g,script in [(a,'tools/register_E837.py'),(b,'tools/qualify_E837_v2.py')]:
  assert g['script']==script and type(g['worker_returncode']) is int and g['worker_returncode']==0
  assert not g['storage_events'] and g['stop_reason'] is None
 ts=[datetime.fromisoformat(t) for t in [a['started_utc'],reg['utc'],a['finished_utc'],b['started_utc'],b['finished_utc']]]
 assert all(t.tzinfo is not None for t in ts) and ts==sorted(ts)
 return True
def preflight(root,reg):
 gs=[]
 for tag in ['E837_registration_v1','E837_qualification_v2']:
  folder=root/'logs/storage_resume_2026_10_03';p=folder/(tag+'.log');assert p.stat().st_size>0
  gs.append(json.loads((folder/(tag+'_guard.json')).read_text()))
 return validate(reg,*gs)
