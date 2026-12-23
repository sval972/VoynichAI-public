from urllib.parse import urlsplit
from tools.LR144_policy import tool_text,stop,span
URL='https://zdb-katalog.de/'
ARGS=dict(open=[dict(ref_id=URL)],response_length='long')
def plan(args):
    if args!=ARGS:raise ValueError('one literal record open only')
    return True
def public_uri(u):
    if type(u) is not str or any(ord(c)<=32 or ord(c)==127 for c in u) or '\\' in u:return False
    try:p=urlsplit(u);return p.scheme=='https' and bool(p.hostname) and p.username is None and p.password is None and p.port in [None,443]
    except ValueError:return False
def gates(s,d):
    if stop(s) or d['shared_stop'] or not d['readable'] or d['explicit_wrong_identity']:p1='NOT_READY'
    elif d['partial_coverage'] or not(d['explicit_ZDB_identifier'] and d['periodical_catalogue_purpose']):p1='UNKNOWN'
    else:p1='CATALOGUE_GATEWAY_METADATA_ONLY'
    p2='LITERAL_PUBLIC_SEARCH_OR_DOCUMENTATION_POINTER_ONLY' if p1=='CATALOGUE_GATEWAY_METADATA_ONLY' and d['public_search_or_documentation_context'] and public_uri(d['public_pointer_literal']) else 'NOT_READY_OR_UNKNOWN'
    return dict(P1=p1,P2=p2,P3='OPERATIVE_RULES_NOT_READY')
def check_observation(s,d):
    for k in ['shared_stop','readable','explicit_wrong_identity','partial_coverage','explicit_ZDB_identifier','periodical_catalogue_purpose','public_search_or_documentation_context','original_manuscript_or_rules_read']:assert type(d[k]) is bool
    assert not d['original_manuscript_or_rules_read'] and d['shared_stop']==stop(s)
    assert type(d['anchors']) is list
    if s is None or s=='':assert not d['anchors'] and not d['readable'] and not d['explicit_ZDB_identifier'] and not d['periodical_catalogue_purpose'] and not d['public_search_or_documentation_context']
    else:assert d['anchors']
    for a in d['anchors']:assert span(s,a['literal'],a['start'])=={k:a[k] for k in ['start','end','literal']}
    required=[]
    if d['explicit_ZDB_identifier']:required.append('IDENTIFIER')
    if d['periodical_catalogue_purpose']:required+=['CATALOGUE_PURPOSE']
    if d['public_search_or_documentation_context']:required+=['DIGITISED_CONTEXT','PUBLIC_POINTER'];assert public_uri(d['public_pointer_literal']) and any(a['role']=='PUBLIC_POINTER' and a['literal']==d['public_pointer_literal'] for a in d['anchors'])
    assert all(any(a['role']==role for a in d['anchors']) for role in required)
    return gates(s,d)
