"""Literal selected-text anchors and claim limits; one semantic observer only."""
def check(a,audit,usable):
    flags=['HOMUS_identity','explicit_pen_down_up_stroke_definition','capture_device_documented']
    assert type(a)is dict and set(a)=={'flags','primary','anchors','explanation','semantic_observers','source_status','physical_pen_contacts_proven','native_or_dataset_admitted','usable_selected_window'}
    assert type(a['flags'])is dict and set(a['flags'])==set(flags)and type(a['anchors'])is dict and set(a['anchors'])==set(flags)
    assert type(a['semantic_observers'])is int and a['semantic_observers']==1 and a['source_status']=='DOCUMENTARY_ASSERTIONS_ONLY'and a['physical_pen_contacts_proven']is False and a['native_or_dataset_admitted']is False
    assert type(a['usable_selected_window'])is bool and a['usable_selected_window']is usable and type(a['explanation'])is str and len(a['explanation'])<=4000
    words=0
    for flag in flags:
        value=a['flags'][flag];anchors=a['anchors'][flag];assert value is None or type(value)is bool
        if value is None:assert anchors is None
        else:
            assert usable and type(anchors)is dict and set(anchors)=={'A','B'}
            for role in ['A','B']:
                row=anchors[role];assert type(row)is dict and set(row)=={'physical_PDF_page','text'}and type(row['physical_PDF_page'])is int and type(row['text'])is str and 0<len(row['text'])<=240
                page=next((p for p in audit['text_witnesses'][role]['pages']if p['physical_PDF_page']==row['physical_PDF_page']),None);assert page is not None and type(page['text'])is str and row['text']in page['text'];words+=len(row['text'].split())
    assert words<=25
    f=a['flags'];expected=True if f['HOMUS_identity']is True and f['explicit_pen_down_up_stroke_definition']is True else False if f['HOMUS_identity']is True and f['explicit_pen_down_up_stroke_definition']is False else None
    assert a['primary']is expected
    if not usable:assert all(v is None for v in f.values())and a['primary']is None
    return dict(mechanical_check='PASS',primary=expected,semantic_observers=1,independent_semantic_verification=False,physical_pen_contacts_proven=False,native_or_dataset_admitted=False,quoted_anchor_words=words,source_contract_not_hardware_calibration=True)
