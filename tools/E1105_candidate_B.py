"""Independent literal URL/anchor traversal; still no independent semantic observer."""
import re
def check(v,text):
    assert type(v) is dict and sorted(v)==['association','candidate','primary','reason','semantic_observers','usable']
    assert type(v['usable']) is bool and type(v['semantic_observers']) is int and v['semantic_observers']==1
    assert v['primary'] is None or type(v['primary']) is bool
    assert type(v['reason']) is str and 0<len(v['reason'])<=6000
    if v['candidate'] is None:
        answer=False if v['usable'] else None
        assert v['association'] is None
    else:
        assert type(v['candidate']) is str
        m=re.fullmatch(r'https://itscj[.]ipsj[.]or[.]jp(/[^?#\s]*)',v['candidate']);assert m
        assert m.group(1) not in ('/','/iso-ir','/iso-ir/')
        a=v['association'];assert sorted(a)==['end','quote','start']
        assert type(a['start']) is int and type(a['end']) is int and type(a['quote']) is str
        assert 0<=a['start']<a['end']<=len(text)
        assert ''.join(text[i] for i in range(a['start'],a['end']))==a['quote']
        assert v['candidate'] in a['quote'] and v['candidate'] in text
        assert 'Bliss' in a['quote'] or ('169' in a['quote'] and 'ISO' in a['quote'])
        assert v['usable'] is True;answer=True
    assert v['primary'] is answer
    return answer
