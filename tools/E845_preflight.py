from datetime import datetime
def validate(reg,a,b):
 for x,script in [(a,'tools/register_E845.py'),(b,'tools/qualify_E845.py')]:assert x['script']==script and type(x['worker_returncode']) is int and x['worker_returncode']==0 and not x['storage_events'] and x['stop_reason'] is None
 ts=[datetime.fromisoformat(v) for v in [a['started_utc'],reg['utc'],a['finished_utc'],b['started_utc'],b['finished_utc']]];assert all(t.tzinfo is not None for t in ts) and ts==sorted(ts)
 return True
