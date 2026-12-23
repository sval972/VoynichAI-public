from datetime import datetime

def validate(reg,g1,g2):
 for g,script in [(g1,'tools/register_LR152.py'),(g2,'tools/qualify_LR152.py')]:
  assert g['script']==script and type(g['worker_returncode']) is int and g['worker_returncode']==0 and type(g['storage_events']) is list and not g['storage_events'] and g['stop_reason'] is None
 times=[datetime.fromisoformat(x) for x in [g1['started_utc'],reg['utc'],g1['finished_utc'],g2['started_utc'],g2['finished_utc']]]
 assert all(t.tzinfo is not None for t in times) and times==sorted(times)
 return True
