"""Documentary assertions and literal mechanics; one semantic observer, no physical truth."""
import re,urllib.parse
from tools.E1077_assessment import literal
HOSTS={'bl.uk','www.bl.uk','iiif.bl.uk','bl.digirati.io'}
KEYS={'identity','same_text_relation','record_specific_digital_pointer'}

def check(a,source,raised=False):
    assert type(a)is dict and set(a)=={'flags','primary','digital_URI','anchors','explanation','semantic_observers','source_identity','usable_metadata_window'}
    f=a['flags'];assert type(f)is dict and set(f)==KEYS and all(v is None or type(v)is bool for v in f.values())
    expected=False if f['identity']is False or f['same_text_relation']is False else True if f['identity']is True and f['same_text_relation']is True else None
    assert a['primary']is expected and a['source_identity']=='CATALOGUE_ASSERTIONS_ONLY'and type(a['semantic_observers'])is int and a['semantic_observers']==1 and type(a['usable_metadata_window'])is bool and type(a['explanation'])is str and 0<len(a['explanation'])<=4000
    anchors=a['anchors'];assert type(anchors)is dict and set(anchors)=={'identity','same_text_relation','pointer_context'}
    assert all(v is None or type(v)is str and 0<len(v)<=240 for v in anchors.values())and sum(len(v.split())for v in anchors.values()if v is not None)<=25
    def texts(v):
        if type(v)is str:yield v
        elif type(v)is list:
            for x in v:yield from texts(x)
        elif type(v)is dict:
            for x in v.values():yield from texts(x)
    strings=list(texts(source))
    for anchor in anchors.values():
        if anchor is not None:assert any(anchor in t for t in strings)
    for key in ['identity','same_text_relation']:
        if f[key]is not None:assert a['usable_metadata_window']and anchors[key]is not None
    if f['identity']is True:assert re.search(r'(?<![A-Za-z0-9])10037(?![A-Za-z0-9])',anchors['identity'],re.ASCII)
    if f['same_text_relation']is not None:assert f['identity']is True
    if f['record_specific_digital_pointer']is not None:assert a['usable_metadata_window']
    if f['record_specific_digital_pointer']is True:
        assert f['identity']is True and anchors['pointer_context']is not None
        uri=a['digital_URI'];assert type(uri)is str and 0<len(uri)<=4096 and uri.startswith('https://')and not any(ord(c)<33 or c.isspace()or c in'"<>`\\'for c in uri)
        u=urllib.parse.urlsplit(uri);assert u.scheme=='https'and u.netloc in HOSTS and u.username is None and u.password is None and u.port is None and u.path not in ['', '/', '/manuscripts','/manuscripts/','/manifest','/manifest/']
        if u.path in ['/uv','/uv/','/viewer','/viewer/']:assert re.search(r'(?:^|[?&#])(?:manifest|ref|id)=[^&#]+',u.query+'#'+u.fragment)
        assert any(literal(t,uri)for t in strings)
    else:assert a['digital_URI']is None
    if not a['usable_metadata_window']or raised or(type(source)is dict and source.get('isError')is True):
        assert all(v is None for v in f.values())and expected is None and all(v is None for v in anchors.values())and a['digital_URI']is None
    return dict(mechanical_check='PASS',primary=expected,semantic_observers=1,independent_semantic_verification=False,digital_pointer_does_not_gate_primary=True,physical_same_word_or_image_truth=False,native_or_encoder_admitted=False,quoted_anchor_words=sum(len(v.split())for v in anchors.values()if v is not None))
