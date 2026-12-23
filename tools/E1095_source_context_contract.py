from datetime import datetime,timedelta
def check(g,intent,acquisition,url,plan_sha,permit_sha):
    assert g['script']=='tools/run_E1095_source_OP.py' and type(g['worker_returncode']) is int and g['worker_returncode']==0 and g['stop_reason'] is None and g['storage_events']==[]
    assert type(g['worker_pid']) is type(intent['creator_pid']) is int and g['worker_pid']==intent['creator_pid']>0
    assert intent['url']==url and type(intent['request_ordinal']) is int and intent['request_ordinal']==1 and intent['prospective_execution_spec_SHA256']==plan_sha and intent['launch_permit_SHA256']==permit_sha
    values=[g['started_utc'],intent['utc'],acquisition['utc'],g['finished_utc']]
    assert all(type(v) is str for v in values);ts=[datetime.fromisoformat(v.replace('Z','+00:00')) for v in values]
    assert all(t.tzinfo is not None and t.utcoffset()==timedelta(0) for t in ts) and ts[0]<=ts[1]<=ts[2]<=ts[3]
    return True
