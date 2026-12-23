def complete(guard,dispatch):
 if type(guard)is not dict or type(dispatch)is not dict:return False
 return type(guard.get('worker_returncode'))is int and guard['worker_returncode']==0 and guard.get('storage_events')==[]and guard.get('stop_reason')is None and type(guard.get('finished_utc'))is str and type(guard.get('started_utc'))is str and guard['finished_utc']>=guard['started_utc']and dispatch.get('status')=='PASS_CHECKED_STAGE'and dispatch.get('bound_bytes_unchanged')is True

def require_completed_launch():
 from tools import E999_io as io
 tag='OP_E999_launch_gate_v1';g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');d=io.read('logs/stage_dispatch/'+tag+'/return.json')
 if not complete(g,d):raise ValueError('exact launch terminal incomplete')
