"""Failure receipt validator: never converts the original missing guard into PASS."""
from datetime import datetime
import hashlib
PARTIAL='PARTIAL_MISSING_ORIGINAL_REGISTRATION_GUARD'
def validate_failure(launch,result,guard,raw,registration_guard_exists=False,original_audit_exists=False):
 assert registration_guard_exists is False and original_audit_exists is False
 for x in [launch,result,guard]:assert type(x) is dict
 for key in ['child_pid','parent_pid']:
  assert type(launch[key]) is int and launch[key]>0 and launch[key]==result[key]
 assert launch['parent_pid']==guard['worker_pid'] and launch['command']==result['command']
 assert result['child_ended'] is True and result['timeout'] is False
 assert type(result['returncode']) is int and result['returncode']==1
 assert type(guard['worker_returncode']) is int and guard['worker_returncode']==1
 assert type(guard['storage_events']) is list and guard['storage_events']==[] and guard['stop_reason'] is None
 times=[datetime.fromisoformat(x) for x in [guard['started_utc'],launch['utc'],result['utc'],guard['finished_utc']]]
 assert all(x.tzinfo is not None for x in times) and times==sorted(times)
 for label in ['stdout','stderr']:
  receipt=result[label+'_raw'];data=raw[label]
  assert type(data) is bytes and type(receipt['bytes']) is int and len(data)==receipt['bytes'] and hashlib.sha256(data).hexdigest()==receipt['sha256']
 return PARTIAL
