"""Prospective orchestration gate before source access, not a retrospective repair."""
from datetime import datetime
import json
def validate(reg,registration,qualification):
 assert type(reg) is dict and type(registration) is dict and type(qualification) is dict
 for g,script in [(registration,'tools/prepare_E839_registration.py'),(qualification,'tools/qualify_E839_v3.py')]:
  assert g['script']==script and type(g['worker_returncode']) is int and g['worker_returncode']==0
  assert type(g['storage_events']) is list and not g['storage_events'] and g['stop_reason'] is None
 times=[datetime.fromisoformat(s) for s in [registration['started_utc'],reg['utc'],registration['finished_utc'],qualification['started_utc'],qualification['finished_utc']]]
 assert all(t.tzinfo is not None for t in times) and times==sorted(times)
 return True
def preflight(root,reg):
 guards=[]
 for tag in ['E839_registration_v1','E839_qualification_v3']:
  folder=root/'logs/storage_resume_2026_10_03';log=folder/(tag+'.log');record=folder/(tag+'_guard.json')
  assert log.is_file() and log.stat().st_size>0 and record.is_file()
  guards.append(json.loads(record.read_text(encoding='utf8')))
 return validate(reg,*guards)
