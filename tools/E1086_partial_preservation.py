"""E1086 stopped before extraction: strict typed disposition and stat/opaque hashes."""
def validate(p,exists,hashes):
    assert p['P0']=='PARTIAL_REQUIRED_WORKERS_PRE_EXTRACTION_RUNTIME_MISMATCH'and p['primary']is None and p['is_original_P0_partial']is True and p['additional_original_P0_partial']is True
    for k,v in [('actual_text_API_calls',0),('actual_source_window_views',0),('actual_new_GETs',0),('workers_started',2)]:assert type(p[k])is int and p[k]==v
    for k in ['all_owned_children_ended','source_identity_preserved','no_original_rerun_or_backfill','no_source_text_or_pointer_mining']:assert p[k]is True
    assert type(exists)is list and exists and all(x is False for x in exists)and hashes is True;return True
def check():
    from tools.E896_common import read,local,sha
    from tools.E1074_partial_preservation import check as old
    assert old();p=read('data/metadata/E1086_process_partial.json');return validate(p,[local(x).exists()for x in p['original_missing_paths']],all(sha(x)==h for x,h in p['bindings'].items()))
