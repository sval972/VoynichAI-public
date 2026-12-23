from datetime import datetime

def validate(reg,registration,qualification):
 for g,script in [(registration,'tools/prepare_E834_registration_v2.py'),(qualification,'tools/qualify_E834.py')]:
  assert g['script']==script and type(g['worker_returncode']) is int and g['worker_returncode']==0
  assert type(g['storage_events']) is list and not g['storage_events'] and g['stop_reason'] is None
 times=[datetime.fromisoformat(s) for s in [registration['started_utc'],reg['utc'],registration['finished_utc'],qualification['started_utc'],qualification['finished_utc']]]
 assert all(t.tzinfo is not None for t in times) and times==sorted(times)
 return True
