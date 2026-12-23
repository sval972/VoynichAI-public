from datetime import datetime
def validate(reg,a,b):
 for g,s in [(a,'tools/register_E847.py'),(b,'tools/qualify_E847_v2.py')]:assert g['script']==s and type(g['worker_returncode'])is int and g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
 ts=[datetime.fromisoformat(v) for v in [a['started_utc'],reg['utc'],a['finished_utc'],b['started_utc'],b['finished_utc']]];assert all(t.tzinfo is not None for t in ts) and ts==sorted(ts);return True
