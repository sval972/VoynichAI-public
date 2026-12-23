"""Stat/opaque-hash preservation only; never parse the closed source aggregate."""
def validate(p,exists,hashes):
    assert p['P0']=='PARTIAL_ORIGINAL_SOURCE_TEXT_RECEIPT_BYTE_MISMATCH' and p['primary'] is None
    for key in ['is_original_P0_partial','additional_original_P0_partial','whole_display_observed_complete','all_owned_children_ended','source_identity_preserved','no_original_rerun_or_backfill','no_source_text_or_pointer_mining']:assert p[key] is True
    for key in ['whole_exact_byte_receipt','semantic_assessment_performed','normal_closure_performed']:assert p[key] is False
    for key,value in [('source_reader_workers_started',2),('actual_window_displays',1),('new_GETs',0),('image_views',0)]:assert type(p[key]) is int and p[key]==value
    assert type(exists) is list and exists and all(x is False for x in exists) and hashes is True
    return True
def check():
    from tools.E896_common import read,local,sha
    from tools.E1086_partial_preservation import check as prior
    assert prior();p=read('data/metadata/E1092_process_partial.json')
    return validate(p,[local(x).exists() for x in p['original_missing_paths']],all(sha(x)==h for x,h in p['bindings'].items()))
