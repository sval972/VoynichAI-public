"""Separate URI, source-token, field/pager/record and stop implementation."""
import re
from tools.E781_reference import decode
from tools.E789_reference import named
PREFIX='https://tecabml.contentdm.oclc.org/digital/bl/dmwebservices/index.php?q='
def valid_token(t):return isinstance(t,str) and re.fullmatch('[A-Za-z0-9_-]{1,100}',t,flags=re.ASCII) is not None
def reference_token(rows):
    if not isinstance(rows,list):return dict(ready=False,reason='SOURCE_LIST_NOT_READY')
    for i,d in enumerate(rows):
        if isinstance(d,dict) and isinstance(d.get('name'),str) and named(d['name']):
            token=d.get('secondary_alias');ok=valid_token(token)
            return dict(ready=ok,reason='LITERAL_SECONDARY_ALIAS' if ok else 'UNSAFE_OR_MISSING_SECONDARY_ALIAS',row_index=i,token=token)
    return dict(ready=False,reason='NO_PARENT_LABEL_LEAD')
def expected_url(i,t):
    if type(i)!=int or i not in [0,1,2] or not valid_token(t):raise ValueError('index/token')
    if i==0:return PREFIX+'dmGetCollectionFieldInfo/'+t+'/json'
    search=('title%5EPlut.30.29%5Eexact%5Eand','title%5EPlut.%2B30.29%5Eexact%5Eand')[i-1]
    return PREFIX+'dmQuery/'+t+'/'+search+'/title/title/20/1/1/0/0/0/0/0/json'
def accepted_http(r,u):
    if r.get('status')!=200 or r.get('url')!=u or r.get('resolved_url')!=u or r.get('error') is not None:return False
    if r.get('content_type') not in ['text/plain','text/json','application/json']:return False
    enc=r.get('content_encoding','identity');s=r.get('stream')
    if not isinstance(enc,str) or enc.lower() not in ['','identity'] or not isinstance(s,dict):return False
    return s.get('complete') is True and s.get('eof_seen') is True and s.get('termination')=='eof' and s.get('exception') is None and (s.get('declared_length_matches') is True or s.get('declared_length_matches') is None)
def reference_stop(r,body):
    prefix=body.lstrip().lower()
    if r.get('status') in [401,403,429] or r.get('content_type') in ['text/html','application/xhtml+xml'] or prefix.startswith(b'<html') or prefix.startswith(b'<!doctype html'):return 'ACCESS_OR_HTML_STOP'
    s=r.get('stream')
    if r.get('error') is not None or not isinstance(s,dict) or not all(s.get(x) is True for x in ['complete','eof_seen']) or s.get('termination')!='eof' or s.get('exception') is not None or s.get('declared_length_matches') is False:return 'TRANSFER_NOT_READY_STOP'
    return None
def number(x):
    if type(x)==int and x>=0:return str(x)
    if isinstance(x,str) and len(x)>0 and all(c in '0123456789' for c in x):return x.lstrip('0') or '0'
    return None
def ge(value,n):
    b=str(n)
    if len(value)!=len(b):return len(value)>len(b)
    return value>=b
def reference_fields(v):
    if not isinstance(v,list) or len(v)>500:return dict(P2='FIELD_SCHEMA_NOT_READY',title_field_ready=False)
    for d in v:
        if not isinstance(d,dict) or any(not isinstance(d.get(k),str) or len(d[k])==0 for k in ['name','nick']):return dict(P2='FIELD_SCHEMA_NOT_READY',title_field_ready=False)
    rows=[dict(index=i,name=d['name'],nick=d['nick'],source_JSON_pointer=f'/{i}') for i,d in enumerate(v)]
    indices=[i for i,d in enumerate(v) if d['nick']=='title'];ready=len(indices)==1 and valid_token(v[indices[0]]['nick'])
    return dict(P2='FIELD_SCHEMA_ONLY',title_field_ready=ready,field_count=len(rows),fields=rows,title_field_indices=indices,visibility_config_uninterpreted=True)
def reference_query(v):
    if not isinstance(v,dict) or 'error' in v or 'errcode' in v or ('success' in v and v['success'] is not True):return dict(P2='QUERY_SCHEMA_NOT_READY',P3='NOT_READY')
    pager=v.get('pager');records=v.get('records')
    if not isinstance(pager,dict) or not isinstance(records,list) or len(records)>20:return dict(P2='QUERY_SCHEMA_NOT_READY',P3='NOT_READY')
    values=[number(pager.get(k)) for k in ['start','maxrecs','total']]
    if None in values or not ge(values[1],1) or ge(values[1],21) or not ge(values[2],len(records)):return dict(P2='QUERY_SCHEMA_NOT_READY',P3='NOT_READY')
    bad=[]
    for i,d in enumerate(records):
        pointer=d.get('pointer') if isinstance(d,dict) else None
        good=(type(pointer)==int and pointer>=0) or (isinstance(pointer,str) and 1<=len(pointer)<=10 and all(c in '0123456789' for c in pointer))
        if not isinstance(d,dict) or any(not isinstance(d.get(k),str) or not d[k] for k in ['title','collection']) or not good:bad.append(i)
    if bad:return dict(P2='QUERY_SCHEMA_NOT_READY',P3='NOT_READY',invalid_record_indices=bad)
    rows=[]
    for i,d in enumerate(records):rows.append(dict(index=i,title=d['title'],collection=d['collection'],pointer=d['pointer'],locator_lead=d['title'].casefold() in ['plut.30.29','plut. 30.29'] and d['collection'] in ['/plutei','plutei'],source_JSON_pointer=f'/records/{i}'))
    return dict(P2='QUERY_METADATA_SCHEMA_ONLY',P3='MODERN_LOCATOR_METADATA_LEAD_ONLY' if any(d['locator_lead'] for d in rows) else 'NO_QUALIFIED_LOCATOR',pager_reported={k:pager[k] for k in ['start','maxrecs','total']},records=rows,returned_records=len(rows),witness_identity=False)
def inspect(i,r,body,u):
    if not accepted_http(r,u):return dict(P1='NOT_READY',P2='NOT_READY',reason='HTTP_OR_TRANSFER_NOT_READY',title_field_ready=False)
    if len(body)>2097152:return dict(P1='NOT_READY',P2='NOT_READY',reason='BODY_CAP_EXCEEDED',title_field_ready=False)
    try:v=decode(body)
    except (ValueError,UnicodeError,RecursionError,OverflowError):return dict(P1='NOT_READY',P2='NOT_READY',reason='STRICT_JSON_NOT_READY',title_field_ready=False)
    return dict(P1='COMPLETE_JSON_ENTITY_ONLY',raw_source_preserves_all_fields_types_order_duplicates=True,**(reference_fields(v) if i==0 else reference_query(v)))
