"""Literal anchors and preregistered three-valued classification; not semantic truth."""
from tools.E1104_pipeline import *

def anchor(text,a):
    assert type(a) is dict and set(a)=={'start','end','quote'}
    assert type(a['start']) is int and type(a['end']) is int and type(a['quote']) is str
    assert 0<=a['start']<a['end']<=len(text) and text[a['start']:a['end']]==a['quote']
    return True

def validate(value,texts):
    assert type(value) is dict and set(value)=={'experiment','physical_page','primary','witnesses','compatibility','explanation','semantic_observers'}
    assert value['experiment']=='E1104' and type(value['physical_page']) is int and value['physical_page']==3
    assert type(value['semantic_observers']) is int and value['semantic_observers']==1
    assert type(value['explanation']) is str and 0<len(value['explanation'])<=6000
    assert value['primary'] is None or type(value['primary']) is bool
    assert value['compatibility'] in ('COMPATIBLE','CONFLICTING','UNASSESSED')
    assert set(value['witnesses'])==set(ROLES)
    complete=[];usable=[]
    for role in ROLES:
        w=value['witnesses'][role];text=texts[role]
        assert type(w) is dict and set(w)=={'readability','composition','derivations','missing_or_uncertain','first_two_eligible_order_attested'}
        assert w['readability'] in ('USABLE','GRAPHIC_DEPENDENT','UNREADABLE','UNCERTAIN')
        assert type(w['missing_or_uncertain']) is str and 0<len(w['missing_or_uncertain'])<=6000
        assert type(w['first_two_eligible_order_attested']) is bool
        if w['composition'] is not None:anchor(text,w['composition'])
        assert type(w['derivations']) is list and len(w['derivations'])<=2
        last=-1
        for d in w['derivations']:
            assert set(d)=={'components','operation','result','explanation'}
            assert type(d['components']) is list and len(d['components'])>=2
            for a in d['components']+[d['operation'],d['result']]:anchor(text,a)
            assert d['result']['start']>last;last=d['result']['start']
            assert type(d['explanation']) is str and 0<len(d['explanation'])<=2000
        usable.append(w['readability']=='USABLE')
        complete.append(w['composition'] is not None and len(w['derivations'])==2 and w['first_two_eligible_order_attested'])
    expected=True if all(usable) and all(complete) and value['compatibility']=='COMPATIBLE' else (
        False if all(usable) and not any(complete) and value['compatibility']=='COMPATIBLE' else None)
    assert value['primary'] is expected
    return expected

def independent(value,texts):
    # Separate full traversal and Boolean rule, sharing formal specification and observer.
    assert sorted(value)==sorted(['experiment','physical_page','primary','witnesses','compatibility','explanation','semantic_observers'])
    assert value['experiment']=='E1104' and type(value['physical_page']) is int and value['physical_page']==3
    assert type(value['semantic_observers']) is int and value['semantic_observers']==1
    assert value['primary'] is None or type(value['primary']) is bool
    assert value['compatibility'] in ('COMPATIBLE','CONFLICTING','UNASSESSED')
    assert type(value['explanation']) is str and 0<len(value['explanation'])<=6000
    assert sorted(value['witnesses'])==['mupdf','pypdf']
    outcomes=[]
    for role in ('mupdf','pypdf'):
        item=value['witnesses'][role];references=[]
        assert sorted(item)==sorted(['readability','composition','derivations','missing_or_uncertain','first_two_eligible_order_attested'])
        assert item['readability'] in ('USABLE','GRAPHIC_DEPENDENT','UNREADABLE','UNCERTAIN')
        assert type(item['missing_or_uncertain']) is str and 0<len(item['missing_or_uncertain'])<=6000
        assert type(item['first_two_eligible_order_attested']) is bool
        assert type(item['derivations']) is list and len(item['derivations'])<=2
        if item['composition'] is not None:references.append(item['composition'])
        last=-1
        for row in item['derivations']:
            assert sorted(row)==['components','explanation','operation','result']
            assert type(row['components']) is list and len(row['components'])>=2
            assert type(row['explanation']) is str and 0<len(row['explanation'])<=2000
            assert row['result']['start']>last;last=row['result']['start']
            references.extend(row['components']);references.extend([row['operation'],row['result']])
        for a in references:
            assert sorted(a)==['end','quote','start'] and type(a['quote']) is str
            assert type(a['start']) is int and type(a['end']) is int
            assert a['start']>=0 and a['end']>a['start'] and a['end']<=len(texts[role])
            assert ''.join(texts[role][i] for i in range(a['start'],a['end']))==a['quote']
        outcomes.append((item['readability']=='USABLE',item['composition'] is not None,
                         len(item['derivations'])==2,item['first_two_eligible_order_attested']))
    if value['compatibility']!='COMPATIBLE' or not all(x[0] for x in outcomes):answer=None
    elif all(all(x[1:]) for x in outcomes):answer=True
    elif all(not all(x[1:]) for x in outcomes):answer=False
    else:answer=None
    assert value['primary'] is answer
    return answer

def envelope(value,texts):
    assert type(value) is dict and set(value)=={'source_SHA256','physical_page','assessment'}
    assert value['source_SHA256']==read(SPEC)['source_SHA256']
    assert type(value['physical_page']) is int and value['physical_page']==3
    a=validate(value['assessment'],texts);b=independent(value['assessment'],texts)
    assert a is b
    return a
