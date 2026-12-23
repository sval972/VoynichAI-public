"""Stat-only absent paths and opaque hashes; never load or replay private source text."""
def validate(p,missing_exists,hashes_match):
    assert p['P0']=='PARTIAL_ORIGINAL_SOURCE_TEXT_DELIVERY_TRUNCATED'and p['P1']=='COMPLETE_OBSERVER_RECEIPT_NOT_VERIFIED'
    assert p['primary']is None and p['is_original_P0_partial']is True and p['additional_original_P0_partial']is True
    assert type(p['logical_GET_calls'])is int and p['logical_GET_calls']==1
    assert type(p['text_actors_started'])is int and p['text_actors_started']==2
    for k in ['all_owned_children_ended','exact_original_tool_return_retained','original_intent_consumed_TRUNCATED','no_replay_or_result_mining','normal_reading_and_semantic_and_closure_not_backfilled']:
        assert p[k]is True
    assert p['complete_human_delivery_NOT_VERIFIED']is True and p['exact_visible_and_omitted_extents']=='UNKNOWN'
    assert type(missing_exists)is list and missing_exists and all(v is False for v in missing_exists)and hashes_match is True
    return True

def check():
    from tools.E896_common import read,local,sha
    from tools.OP012_io import no_partial_backfill
    assert no_partial_backfill()
    p=read('data/metadata/E1074_process_partial.json')
    for scope,meta in [('E1070','image_delivery_stop'),('E1073','pre_request_runtime_stop')]:
        assert all(not local(x).exists()for x in read('data/metadata/'+scope+'_'+meta+'.json')['original_missing_paths'])
    return validate(p,[local(x).exists()for x in p['original_missing_paths']],all(sha(path)==h for path,h in p['bindings'].items()))
