"""One fixed request, strict collection-list schema hypothesis, no followups."""
import re
from tools.E781_contract import strict_json
URL='https://tecabml.contentdm.oclc.org/digital/bl/dmwebservices/index.php?q=dmGetCollectionList/json'
CAP=2097152
def http_gate(r):
    if type(r) is not dict:return False
    s=r.get('stream');enc=r.get('content_encoding','identity')
    return bool(r.get('status')==200 and r.get('url')==r.get('resolved_url')==URL and r.get('content_type') in ('application/json','text/json','text/plain') and type(enc) is str and enc.casefold() in ('','identity') and r.get('error') is None and type(s) is dict and s.get('complete') is True and s.get('eof_seen') is True and s.get('termination')=='eof' and s.get('exception') is None and (s.get('declared_length_matches') is True or s.get('declared_length_matches') is None))
def label_lead(name):
    value=name.casefold()
    return bool(re.search(r'\bplutei\b',value) or ('medicea' in value and 'laurenziana' in value))
def body_gate(body):
    if type(body) is not bytes:raise ValueError('body bytes required')
    if len(body)>CAP:return dict(P1='NOT_READY',P2='SCHEMA_NOT_READY',P3='NOT_READY',reason='BODY_CAP_EXCEEDED')
    try:v=strict_json(body)
    except (ValueError,UnicodeError,RecursionError,OverflowError):return dict(P1='NOT_READY',P2='SCHEMA_NOT_READY',P3='NOT_READY',reason='STRICT_JSON_NOT_READY')
    if type(v) is not list or len(v)>2000:return dict(P1='COMPLETE_JSON_ENTITY_ONLY',P2='SCHEMA_NOT_READY',P3='NOT_READY',reason='LIST_SHAPE_OR_COUNT_NOT_READY',raw_top_level_type=type(v).__name__)
    bad=[i for i,x in enumerate(v) if type(x) is not dict or any(type(x.get(k)) is not str or not x[k] for k in ('alias','name'))]
    if bad:return dict(P1='COMPLETE_JSON_ENTITY_ONLY',P2='SCHEMA_NOT_READY',P3='NOT_READY',reason='ROW_SCHEMA_NOT_READY',row_count=len(v),invalid_row_indices=bad)
    rows=[dict(index=i,alias=x['alias'],name=x['name'],label_lead=label_lead(x['name']),source_JSON_pointer='/'+str(i)) for i,x in enumerate(v)]
    return dict(P1='COMPLETE_JSON_ENTITY_ONLY',P2='COLLECTION_LIST_SCHEMA_ONLY' if rows else 'EMPTY_LIST_METADATA_ONLY',P3='PLUTEI_LABEL_LEAD_ONLY' if any(x['label_lead'] for x in rows) else 'NO_QUALIFIED_LABEL',reason='LITERAL_COLLECTION_METADATA_ONLY',row_count=len(rows),rows=rows,raw_source_preserves_all_fields_order_duplicates=True,visibility_fields='UNINTERPRETED_RAW_SOURCE',future_requests=0,witness_identity=False)
def analyze(receipt,body):
    return body_gate(body) if http_gate(receipt) else dict(P1='NOT_READY',P2='SCHEMA_NOT_READY',P3='NOT_READY',reason='HTTP_OR_TRANSFER_NOT_READY')
