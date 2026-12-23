"""Source-literal checks for one observer's BiosecurID candidate attribution, no contract admission."""
import re,urllib.parse
def literal(text,value):
    left=set('"\x27([{<`,†⧉【');right=set('"\x27)]}>`,†⧉】');start=0
    while True:
        at=text.find(value,start)
        if at<0:return False
        end=at+len(value);start=at+1
        if(at==0 or text[at-1].isspace()or text[at-1]in left)and(end==len(text)or text[end].isspace()or text[end]in right):return True
def check(a,source,raised=False):
    assert type(a)is dict and set(a)=={'primary','selected_URL','literal_name_anchor','explanation','semantic_observers','source_identity','usable_discovery_window'}
    assert a['primary']is None or type(a['primary'])is bool;assert type(a['semantic_observers'])is int and a['semantic_observers']==1 and a['source_identity']=='CANDIDATE_ONLY'and type(a['usable_discovery_window'])is bool and type(a['explanation'])is str and len(a['explanation'])<=2400
    if raised or(type(source)is dict and source.get('isError')is True):assert a['primary']is None
    def texts(v):
        if type(v)is str:yield v
        elif type(v)is list:
            for x in v:yield from texts(x)
        elif type(v)is dict:
            for x in v.values():yield from texts(x)
    if a['primary']is True:
        assert a['usable_discovery_window'];url=a['selected_URL'];anchor=a['literal_name_anchor'];assert type(url)is str and 0<len(url)<=2048 and url.isascii()and url.startswith('https://')and not any(c.isspace()or c in'"<>`\\'for c in url);u=urllib.parse.urlsplit(url);assert u.scheme=='https'and u.hostname and u.netloc==u.hostname and(u.hostname=='uam.es'or u.hostname.endswith('.uam.es'))and u.username is None and u.password is None and u.port is None and not u.query and not u.fragment and re.search('biosecurid',u.path,re.I|re.ASCII)
        assert type(anchor)is str and 0<len(anchor)<=200 and len(anchor.split())<=25 and re.search(r'(?<![A-Za-z0-9])BiosecurID(?![A-Za-z0-9])',anchor,re.I|re.ASCII);strings=list(texts(source));assert any(literal(t,url)for t in strings)and any(anchor in t for t in strings)
    else:assert a['selected_URL']is None and a['literal_name_anchor']is None
    if a['primary']is False:assert a['usable_discovery_window']
    if not a['usable_discovery_window']:assert a['primary']is None
    return dict(mechanical_check='PASS',primary=a['primary'],semantic_independent_verification=False,semantic_observers=1,institutional_resource_identity='NOT_VERIFIED',recording_contract_or_dataset_contents='UNREAD_UNASSESSED',first_qualifying_semantic_order_not_independently_checked=True)
