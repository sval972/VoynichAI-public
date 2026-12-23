"""Complete bibliographic field linkage, not independent historical/semantic truth."""
import re,urllib.parse
from tools.E1083_assessment import literal
DOI='10.1109/ICDAR.2011.17'
HOSTS=['doi.org','ieeexplore.ieee.org','www.ieeexplore.ieee.org','ieee.org','www.ieee.org']
def target(title):
    assert type(title) is str
    text=re.sub(r'[ \t\r\n\f\v]+',' ',title).strip(' \t\r\n\f\v')
    return re.fullmatch(r'CASIA (?:on-line|online) and (?:off-line|offline) Chinese handwriting databases',text,re.I|re.ASCII) is not None
def strings(value):
    if type(value) is str:yield value
    elif type(value) is list:
        for x in value:yield from strings(x)
    elif type(value) is dict:
        for x in value.values():yield from strings(x)
def check(a,source,raised=False):
    assert type(a) is dict and set(a)=={'primary','observed_title','observed_DOI','record_URL','explanation','semantic_observers','identity_status','usable_window','primary_record_complete'}
    assert a['primary'] is None or type(a['primary']) is bool
    assert type(a['semantic_observers']) is int and a['semantic_observers']==1 and a['identity_status']=='BIBLIOGRAPHIC_IDENTITY_ONLY' and type(a['usable_window']) is bool and type(a['primary_record_complete']) is bool
    assert type(a['explanation']) is str and 0<len(a['explanation'])<=2400
    if raised or type(source) is dict and source.get('isError') is True:assert a['primary'] is None
    if a['primary'] is None:
        assert a['observed_title'] is a['observed_DOI'] is a['record_URL'] is None and a['primary_record_complete'] is False
    else:
        assert a['usable_window'] is a['primary_record_complete'] is True
        title=a['observed_title'];url=a['record_URL'];assert type(title) is str and 0<len(title)<=350 and type(a['observed_DOI']) is str and a['observed_DOI']==DOI
        assert type(url) is str and 0<len(url)<=2048 and url.isascii() and url.startswith(('http://','https://')) and not any(c.isspace() or c in "\"'<>`\\" for c in url)
        u=urllib.parse.urlsplit(url);assert u.scheme in ['http','https'] and u.hostname in HOSTS and u.netloc==u.hostname and u.username is None and u.password is None and u.port is None and u.path not in ['','/']
        text=list(strings(source));assert any(literal(s,url) for s in text) and any(DOI in s for s in text) and any(title in s for s in text)
        assert a['primary'] is target(title)
    return dict(mechanical_check='PASS_COMPLETE_LITERAL_IDENTITY_FIELDS_ONLY',primary=a['primary'],title_matches_predeclared_target=None if a['primary'] is None else target(a['observed_title']),identity_semantic_association_independently_verified=False,semantic_observers=1,recording_annotation_rights_version_physical_truth='UNREAD_UNASSESSED',no_DOI_or_title_repair=True)
