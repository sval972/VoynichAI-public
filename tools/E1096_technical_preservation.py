"""Owned incomplete trial preservation; no installed runtime or source replay."""
def validate(p,exists,hashes):
    assert p['P0']=='NOT_READY_TECHNICAL_GATE' and p['P1']=='OWNED_REVIEWED_CONTEXT_POST_PERSISTENCE_ASSERTION_STOP' and p['primary'] is None and p['is_original_P0_partial'] is False
    for k,v in [('actual_context_invocations',2),('source_GET_calls',0),('source_entity_bytes',0),('source_views',0)]:assert type(p[k]) is int and p[k]==v
    for k in ['all_owned_children_ended','normal_stages_not_backfilled','no_actual_flow_repeat','original_tool_chains_retained','no_denied_runtime_file_access']:assert p[k] is True
    assert p['automatic_approval_rejection'] is False and p['original_round_trip_cause']=='NOT_INDEPENDENTLY_DIAGNOSED'
    assert type(exists) is list and exists and all(v is False for v in exists) and hashes is True
    return True

def check():
    from tools.E896_common import read,sha,local
    from tools.E1095_technical_preservation import check as old
    assert old();p=read('data/metadata/E1096_owned_context_stop.json')
    return validate(p,[local(x).exists() for x in p['original_missing_paths']],all(sha(x)==h for x,h in p['bindings'].items()))
