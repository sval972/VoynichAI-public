"""Exact witness linkage only: no independent semantic or absence verification."""
def check(a,m):
    assert type(m) is dict and set(m)=={'primary','witnesses','compatible','explanation','semantic_observers','identity_assessment','encoder_ready','physical_graphics_verified'}
    assert m['primary'] is True or m['primary'] is False or m['primary'] is None
    assert m['compatible'] is True or m['compatible'] is False or m['compatible'] is None
    assert type(m['semantic_observers']) is int and m['semantic_observers']==1
    assert m['identity_assessment']=='UNASSESSED_NOT_RECOVERED' and m['encoder_ready'] is False and m['physical_graphics_verified'] is False
    assert type(m['explanation']) is str and m['explanation']
    assert type(m['witnesses']) is dict and set(m['witnesses'])=={'A','B'}
    states=[]
    for role,w in m['witnesses'].items():
        assert type(w) is dict and set(w)=={'condition','composition_anchor','derivations','explanation'}
        assert w['condition'] in ['PRESENT','ABSENT','UNCLEAR'] and type(w['explanation']) is str and w['explanation']
        assert type(w['derivations']) is list and len(w['derivations'])<=2
        text=next((x['text'] for x in (a['witnesses'] or []) if x['reader']==role),None)
        anchor=w['composition_anchor'];assert anchor is None or type(anchor) is str and anchor and a['usable'] and anchor in text
        stop=-1
        for d in w['derivations']:
            assert a['usable'] and type(d) is dict and set(d)=={'anchor','components','operation','result'}
            assert type(d['anchor']) is str and d['anchor'] and d['anchor'] in text
            start=text.find(d['anchor']);assert start>=stop;stop=start+len(d['anchor'])
            assert type(d['components']) is list and len(d['components'])>=2
            assert all(type(x) is str and x and x in d['anchor'] for x in d['components'])
            for key in ['operation','result']:assert type(d[key]) is str and d[key] and d[key] in d['anchor']
        if w['condition']=='PRESENT':assert a['usable'] and anchor is not None and len(w['derivations'])==2
        if w['condition']=='ABSENT':assert a['usable'] and (anchor is None or len(w['derivations'])<2)
        states.append(w['condition'])
    if m['primary'] is True:assert a['usable'] and states==['PRESENT','PRESENT'] and m['compatible'] is True
    elif m['primary'] is False:assert a['usable'] and states==['ABSENT','ABSENT'] and m['compatible'] is None
    else:assert not (states==['PRESENT','PRESENT'] and m['compatible'] is True) and states!=['ABSENT','ABSENT']
    return dict(status='PASS_LITERAL_COMPOSITION_DERIVATION_LINKAGE_ONLY',primary=m['primary'],semantic_observers=1,independent_semantic_verification=False,absence_and_first_eligible_order_not_independently_verified=True,physical_text_completeness='NOT_VERIFIED',encoder_ready=False,physical_graphics_verified=False)
