"""Use the real completed diagnostic controller; never fabricate a final guard."""
def validate_final(g,a):
    assert type(g)is type(a)is dict and g['script']=='tools/run_E1090_OP.py'and type(g['worker_returncode'])is int and g['worker_returncode']==0 and not g['storage_events']and g['stop_reason']is None and type(g['worker_pid'])is int and g['worker_pid']>0
    assert type(a['utc'])is str and g['started_utc']<=a['utc']<=g['finished_utc']and a['P0']=='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended']is True and [v['role']for v in a['actors']]==['GENERATOR','A','B']
    for actor in a['actors']:
        t=actor['terminal'];assert type(t['parent_pid'])is int and t['parent_pid']==g['worker_pid']and type(t['child_pid'])is int and t['child_pid']>0 and type(t['returncode'])is int and t['returncode']==0 and t['child_ended']is True and t['timeout']is False
    return True
