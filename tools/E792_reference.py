"""Separate literal selection, URI and typed descriptive observations."""
import re
from tools.E790_reference import reference_token,valid_token,accepted_http,reference_stop
from tools.E791_reference import records
from tools.E781_reference import decode
FIELDS=('title','subjec','descri','relati','source','creato','contri','date','datazi','rights','dmrecord','find')

def select(query,collections):
    t=reference_token(collections)
    if not t.get('ready'):return dict(ready=False,reason='TOKEN_NOT_READY')
    a=records(query)
    if a.get('P2')!='QUERY_METADATA_SCHEMA_ONLY':return dict(ready=False,reason='QUERY_SOURCE_NOT_READY')
    lead=next((x for x in a['records'] if x['locator_lead']),None)
    if lead is None:return dict(ready=False,reason='NO_QUALIFIED_SOURCE_LEAD')
    return dict(ready=True,reason='FIRST_LITERAL_SOURCE_LEAD',token=t['token'],collection_row_index=t['row_index'],query_record_index=lead['index'],pointer=lead['pointer'],pointer_type=type(lead['pointer']).__name__,source_collection=lead['collection'],source_shelfmark=lead['subjec'])

def ptr_ok(x):return type(x)==int and x>=0 or isinstance(x,str) and 1<=len(x)<=10 and all(c in '0123456789' for c in x)

def url(t,p):
    if not valid_token(t) or not ptr_ok(p):raise ValueError('token/pointer')
    return f'https://tecabml.contentdm.oclc.org/digital/bl/dmwebservices/index.php?q=dmGetItemInfo/{t}/{p}/json'

def describe(v,p):
    if not isinstance(v,dict) or any(k in v for k in ['error','errcode']) or ('success' in v and v['success'] is not True):return dict(P2='METADATA_SCHEMA_NOT_READY',P3='NOT_READY')
    if any(not isinstance(v.get(k),str) or not v[k] for k in ['title','subjec']):return dict(P2='METADATA_SCHEMA_NOT_READY',P3='NOT_READY')
    index=[]
    for key in FIELDS:
        row={'field':key,'present':key in v,'source_JSON_pointer':f'/{key}'}
        if key in v:
            value=v[key];row['value_type']=type(value).__name__
            if isinstance(value,str):
                row['characters']=len(value)
                try:size=len(value.encode('utf-8'));representable=True
                except UnicodeError:size=None;representable=False
                row.update(UTF8_bytes=size,UTF8_scalar_value_representable=representable)
                if key in ['title','descri','source']:row['literal_casefold_phrase_counts']={q:len(re.findall(re.escape(q),value.casefold())) for q in ['ars notaria','ars notoria']}
        index.append(row)
    d=v.get('dmrecord');valid=bool(ptr_ok(d));equal=None
    if valid:equal=(str(d).lstrip('0') or '0')==(str(p).lstrip('0') or '0')
    relation=dict(present='dmrecord' in v,value=d,value_type=type(d).__name__,valid_decimal=valid,equals_requested_pointer=equal)
    return dict(P2='DESCRIPTIVE_METADATA_SCHEMA_ONLY',P3='EXACT_LOCATOR_METADATA_ONLY' if v['subjec'].casefold() in ['plut.30.29','plut. 30.29'] else 'NOT_READY',scalar_field_index=index,dmrecord_relation=relation,witness_identity=False,complete_rules=False,old_to_modern_mapping='UNVERIFIED')

def inspect(r,b,u,p):
    if not accepted_http(r,u):return dict(P1='NOT_READY',P2='NOT_READY',P3='NOT_READY',reason='HTTP_OR_TRANSFER_NOT_READY')
    if len(b)>2097152:return dict(P1='NOT_READY',P2='NOT_READY',P3='NOT_READY',reason='BODY_CAP_EXCEEDED')
    try:v=decode(b)
    except (ValueError,UnicodeError,RecursionError,OverflowError):return dict(P1='NOT_READY',P2='NOT_READY',P3='NOT_READY',reason='STRICT_JSON_NOT_READY')
    return dict(P1='COMPLETE_JSON_ENTITY_ONLY',raw_source_preserves_all_fields_types_order_duplicates=True,**describe(v,p))
