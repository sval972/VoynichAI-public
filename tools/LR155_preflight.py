from datetime import datetime
def validate(reg,a,b):
 for g,script in [(a,'tools/register_LR155.py'),(b,'tools/qualify_LR155.py')]:assert g['script']==script and type(g['worker_returncode'])is int and g['worker_returncode']==0 and not g['storage_events'] and g['stop_reason'] is None
 times=[datetime.fromisoformat(x) for x in [a['started_utc'],reg['utc'],a['finished_utc'],b['started_utc'],b['finished_utc']]];assert all(x.tzinfo is not None for x in times) and times==sorted(times);return True
