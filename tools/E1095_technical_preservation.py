"""Closed source-free gate: metadata/stat/opaque hashes, never the denied runtime path."""
def validate(p,exists,hashes):
    assert p['P0']=='NOT_READY_TECHNICAL_GATE' and p['P1']=='OWNED_REVIEWED_CONTEXT_PRE_SOURCE_PERMISSION_STOP' and p['primary'] is None and p['is_original_P0_partial'] is False
    for key,value in [('owned_reviewed_preflight_invocations',1),('source_GET_calls',0),('source_request_intents',0),('source_entity_bytes',0),('source_HTML_collections',0),('source_views',0)]:assert type(p[key]) is int and p[key]==value
    for key in ['all_owned_children_ended','normal_stages_not_backfilled','no_denied_runtime_file_retry','no_permission_or_context_fallback','original_reviewed_tool_chain_retained']:assert p[key] is True
    assert p['automatic_approval_rejection'] is False and p['underlying_OS_permission_cause']=='NOT_VERIFIED'
    assert type(exists) is list and exists and all(x is False for x in exists) and hashes is True
    return True
def check():
    from tools.E896_common import read,sha,local
    from tools.E1092_partial_preservation import check as old
    assert old();p=read('data/metadata/E1095_pre_source_gate_stop.json')
    return validate(p,[local(x).exists() for x in p['original_missing_paths']],all(sha(x)==h for x,h in p['bindings'].items()))
