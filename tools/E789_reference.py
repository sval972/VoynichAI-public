"""Separate fixed-URL/MIME/schema/label checks; no E789 producer imported."""
import re
from tools.E781_reference import decode
EXPECTED='https://tecabml.contentdm.oclc.org/digital/bl/dmwebservices/index.php?q=dmGetCollectionList/json'
def admitted_http(r):
    if not isinstance(r,dict):return False
    if r.get('status')!=200 or r.get('url')!=EXPECTED or r.get('resolved_url')!=EXPECTED or r.get('error') is not None:return False
    if r.get('content_type') not in ['text/plain','text/json','application/json']:return False
    e=r.get('content_encoding','identity')
    if not isinstance(e,str) or e.lower() not in ['','identity']:return False
    s=r.get('stream')
    if not isinstance(s,dict):return False
    return all(s.get(k) is True for k in ['complete','eof_seen']) and s.get('termination')=='eof' and s.get('exception') is None and (s.get('declared_length_matches') is None or s.get('declared_length_matches') is True)
def named(value):
    s=value.casefold();words=re.findall(r'\w+',s)
    return 'plutei' in words or (s.find('medicea')>=0 and s.find('laurenziana')>=0)
def inspect_body(body):
    if not isinstance(body,bytes):raise ValueError('bytes')
    if len(body)>2097152:return dict(P1='NOT_READY',P2='SCHEMA_NOT_READY',P3='NOT_READY',reason='BODY_CAP_EXCEEDED')
    try:o=decode(body)
    except (ValueError,UnicodeError,RecursionError,OverflowError):return dict(P1='NOT_READY',P2='SCHEMA_NOT_READY',P3='NOT_READY',reason='STRICT_JSON_NOT_READY')
    if not isinstance(o,list) or len(o)>2000:return dict(P1='COMPLETE_JSON_ENTITY_ONLY',P2='SCHEMA_NOT_READY',P3='NOT_READY',reason='LIST_SHAPE_OR_COUNT_NOT_READY',raw_top_level_type=type(o).__name__)
    bad=[]
    for i,d in enumerate(o):
        if not isinstance(d,dict) or not isinstance(d.get('name'),str) or not isinstance(d.get('alias'),str) or d['name']=='' or d['alias']=='':bad.append(i)
    if bad:return dict(P1='COMPLETE_JSON_ENTITY_ONLY',P2='SCHEMA_NOT_READY',P3='NOT_READY',reason='ROW_SCHEMA_NOT_READY',row_count=len(o),invalid_row_indices=bad)
    rows=[]
    for i,d in enumerate(o):rows.append(dict(index=i,alias=d['alias'],name=d['name'],label_lead=bool(named(d['name'])),source_JSON_pointer=f'/{i}'))
    return dict(P1='COMPLETE_JSON_ENTITY_ONLY',P2='COLLECTION_LIST_SCHEMA_ONLY' if len(rows)>0 else 'EMPTY_LIST_METADATA_ONLY',P3='PLUTEI_LABEL_LEAD_ONLY' if any(row['label_lead'] for row in rows) else 'NO_QUALIFIED_LABEL',reason='LITERAL_COLLECTION_METADATA_ONLY',row_count=len(rows),rows=rows,raw_source_preserves_all_fields_order_duplicates=True,visibility_fields='UNINTERPRETED_RAW_SOURCE',future_requests=0,witness_identity=False)
def inspect(r,body):
    if admitted_http(r):return inspect_body(body)
    return dict(P1='NOT_READY',P2='SCHEMA_NOT_READY',P3='NOT_READY',reason='HTTP_OR_TRANSFER_NOT_READY')
