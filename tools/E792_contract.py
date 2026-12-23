"""Literal record selection and descriptive metadata only."""
import re
from tools.E790_contract import source_token,http_gate,stop_gate,CAP
from tools.E791_contract import shelfmark_query
from tools.E781_contract import strict_json
FIELDS=['title','subjec','descri','relati','source','creato','contri','date','datazi','rights','dmrecord','find']
PHRASES=['ars notaria','ars notoria']

def selection(query,collections):
    token=source_token(collections)
    if not token.get('ready'):return dict(ready=False,reason='TOKEN_NOT_READY')
    a=shelfmark_query(query)
    if a.get('P2')!='QUERY_METADATA_SCHEMA_ONLY':return dict(ready=False,reason='QUERY_SOURCE_NOT_READY')
    for r in a['records']:
        if r['locator_lead']:return dict(ready=True,reason='FIRST_LITERAL_SOURCE_LEAD',token=token['token'],collection_row_index=token['row_index'],query_record_index=r['index'],pointer=r['pointer'],pointer_type=type(r['pointer']).__name__,source_collection=r['collection'],source_shelfmark=r['subjec'])
    return dict(ready=False,reason='NO_QUALIFIED_SOURCE_LEAD')

def request_url(token,pointer):
    from tools.E790_contract import safe
    good=(type(pointer) is int and pointer>=0) or (type(pointer) is str and re.fullmatch('[0-9]{1,10}',pointer,re.ASCII))
    if not safe(token) or not good:raise ValueError('token/pointer')
    return 'https://tecabml.contentdm.oclc.org/digital/bl/dmwebservices/index.php?q=dmGetItemInfo/'+token+'/'+str(pointer)+'/json'

def metadata(v,pointer):
    if type(v) is not dict or 'error' in v or 'errcode' in v or ('success' in v and v['success'] is not True) or any(type(v.get(k)) is not str or not v[k] for k in ['title','subjec']):return dict(P2='METADATA_SCHEMA_NOT_READY',P3='NOT_READY')
    rows=[]
    for k in FIELDS:
        r=dict(field=k,present=k in v,source_JSON_pointer='/'+k)
        if k in v:
            x=v[k];r['value_type']=type(x).__name__
            if type(x) is str:
                r['characters']=len(x)
                try:r['UTF8_bytes']=len(x.encode('utf8'));r['UTF8_scalar_value_representable']=True
                except UnicodeError:r['UTF8_bytes']=None;r['UTF8_scalar_value_representable']=False
                if k in ['title','descri','source']:r['literal_casefold_phrase_counts']={p:x.casefold().count(p) for p in PHRASES}
        rows.append(r)
    d=v.get('dmrecord');valid=(type(d) is int and d>=0) or (type(d) is str and re.fullmatch('[0-9]{1,10}',d,re.ASCII) is not None)
    relation=dict(present='dmrecord' in v,value=d,value_type=type(d).__name__,valid_decimal=bool(valid),equals_requested_pointer=(str(d).lstrip('0') or '0')==(str(pointer).lstrip('0') or '0') if valid else None)
    return dict(P2='DESCRIPTIVE_METADATA_SCHEMA_ONLY',P3='EXACT_LOCATOR_METADATA_ONLY' if v['subjec'].casefold() in ['plut.30.29','plut. 30.29'] else 'NOT_READY',scalar_field_index=rows,dmrecord_relation=relation,witness_identity=False,complete_rules=False,old_to_modern_mapping='UNVERIFIED')

def analyze(r,body,url,pointer):
    if not http_gate(r,url):return dict(P1='NOT_READY',P2='NOT_READY',P3='NOT_READY',reason='HTTP_OR_TRANSFER_NOT_READY')
    if len(body)>CAP:return dict(P1='NOT_READY',P2='NOT_READY',P3='NOT_READY',reason='BODY_CAP_EXCEEDED')
    try:v=strict_json(body)
    except (ValueError,UnicodeError,RecursionError,OverflowError):return dict(P1='NOT_READY',P2='NOT_READY',P3='NOT_READY',reason='STRICT_JSON_NOT_READY')
    return dict(P1='COMPLETE_JSON_ENTITY_ONLY',raw_source_preserves_all_fields_types_order_duplicates=True,**metadata(v,pointer))
