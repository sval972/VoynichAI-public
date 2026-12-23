from datetime import datetime
def validate(reg,registration,qualification):
 for g,script in [(registration,'tools/register_E844_v2.py'),(qualification,'tools/qualify_E844_v2.py')]:
  assert g['script']==script and type(g['worker_returncode']) is int and g['worker_returncode']==0 and not g['storage_events'] and g['stop_reason'] is None
 times=[datetime.fromisoformat(x) for x in [registration['started_utc'],reg['utc'],registration['finished_utc'],qualification['started_utc'],qualification['finished_utc']]]
 assert all(x.tzinfo is not None for x in times) and times==sorted(times)
 return True
