"""Literal pointer/schema checks only, one observer; no annotation admission."""
import re,urllib.parse
from tools.E1083_assessment import literal
def check(a,source,raised=False):
    assert type(a) is dict and set(a)=={'primary','selected_URL','literal_name_anchor','explanation','semantic_observers','source_identity','usable_discovery_window'}
    assert a['primary'] is None or type(a['primary']) is bool
    assert type(a['semantic_observers']) is int and a['semantic_observers']==1 and a['source_identity']=='CANDIDATE_ONLY' and type(a['usable_discovery_window']) is bool
    assert type(a['explanation']) is str and 0<len(a['explanation'])<=2400
    if raised or type(source) is dict and source.get('isError') is True:assert a['primary'] is None
    def texts(v):
        if type(v) is str:yield v
        elif type(v) is list:
            for x in v:yield from texts(x)
        elif type(v) is dict:
            for x in v.values():yield from texts(x)
    if a['primary'] is True:
        assert a['usable_discovery_window'];url=a['selected_URL'];anchor=a['literal_name_anchor']
        assert type(url) is str and 0<len(url)<=2048 and url.isascii() and url.startswith(('https://','http://')) and not any(c.isspace() or c in "\"'<>`\\" for c in url)
        u=urllib.parse.urlsplit(url);assert u.scheme in ['http','https'] and u.hostname in ['archive.org','www.archive.org'] and u.netloc==u.hostname and u.username is None and u.password is None and u.port is None and not u.query and not u.fragment and u.path not in ['', '/']
        assert re.fullmatch(r'/details/[A-Za-z0-9][A-Za-z0-9_-]{0,79}/?',u.path,re.ASCII)
        assert type(anchor) is str and 0<len(anchor)<=200 and len(anchor.split())<=25
        for word in ['Shelton','Tachygraphy']:assert re.search(r'(?<![A-Za-z0-9])'+word+r'(?![A-Za-z0-9])',anchor,re.I|re.ASCII)
        strings=list(texts(source));assert any(literal(t,url) for t in strings) and any(anchor in t for t in strings)
    else:assert a['selected_URL'] is None and a['literal_name_anchor'] is None
    if a['primary'] is False:assert a['usable_discovery_window']
    if not a['usable_discovery_window']:assert a['primary'] is None
    return dict(mechanical_check='PASS_LITERAL_POINTER_ONLY',primary=a['primary'],semantic_independent_verification=False,semantic_observers=1,provider_identity='NOT_VERIFIED',annotations_rights_version_split_role='UNREAD_UNASSESSED',first_qualifying_semantic_order_not_independently_checked=True)
