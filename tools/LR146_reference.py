from urllib.parse import urlparse
from tools.LR144_reference import text,blocked,anchor
def plan(args):
    expected={'open':[{'ref_id':'https://zdb-katalog.de/'}],'response_length':'long'}
    if args!=expected:raise ValueError('fixed metadata request')
    return True
def pointer(value):
    if not isinstance(value,str) or chr(92) in value or any(ord(c)<33 or ord(c)==127 for c in value):return False
    try:p=urlparse(value);port=p.port
    except ValueError:return False
    return p.scheme=='https' and bool(p.hostname) and p.username is None and p.password is None and port in (None,443)
def gates(s,d):
    p1='CATALOGUE_GATEWAY_METADATA_ONLY'
    if blocked(s) or d['shared_stop'] or not d['readable'] or d['explicit_wrong_identity']:p1='NOT_READY'
    elif d['partial_coverage'] or not d['explicit_ZDB_identifier'] or not d['periodical_catalogue_purpose']:p1='UNKNOWN'
    p2='NOT_READY_OR_UNKNOWN'
    if p1=='CATALOGUE_GATEWAY_METADATA_ONLY' and d['public_search_or_documentation_context'] and pointer(d['public_pointer_literal']):p2='LITERAL_PUBLIC_SEARCH_OR_DOCUMENTATION_POINTER_ONLY'
    return {'P1':p1,'P2':p2,'P3':'OPERATIVE_RULES_NOT_READY'}
def observation(s,d):
    for name in ('shared_stop','readable','explicit_wrong_identity','partial_coverage','explicit_ZDB_identifier','periodical_catalogue_purpose','public_search_or_documentation_context','original_manuscript_or_rules_read'):assert type(d[name])==bool
    assert d['original_manuscript_or_rules_read'] is False and d['shared_stop']==blocked(s) and isinstance(d['anchors'],list)
    if s is None or s=='':assert len(d['anchors'])==0 and not any(d[k] for k in ['readable','explicit_ZDB_identifier','periodical_catalogue_purpose','public_search_or_documentation_context'])
    else:assert len(d['anchors'])>0
    for a in d['anchors']:assert anchor(s,a['literal'],a['start'])=={k:a[k] for k in ('start','end','literal')}
    roles={a['role'] for a in d['anchors']}
    if d['explicit_ZDB_identifier']:assert 'IDENTIFIER' in roles
    if d['periodical_catalogue_purpose']:assert {'CATALOGUE_PURPOSE'}<=roles
    if d['public_search_or_documentation_context']:
        assert {'DIGITISED_CONTEXT','PUBLIC_POINTER'}<=roles and pointer(d['public_pointer_literal']) and any(a['literal']==d['public_pointer_literal'] and a['role']=='PUBLIC_POINTER' for a in d['anchors'])
    return gates(s,d)
