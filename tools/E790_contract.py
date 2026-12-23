"""Frozen source-token/field gate and fixed locator metadata queries."""
import re
from urllib.parse import quote
from tools.E781_contract import strict_json
from tools.E789_contract import label_lead
BASE='https://tecabml.contentdm.oclc.org/digital/bl/dmwebservices/index.php?q='
TITLES=['Plut.30.29','Plut. 30.29'];CAP=2097152
def safe(token):return type(token) is str and re.fullmatch(r'[A-Za-z0-9_-]{1,100}',token,re.ASCII) is not None
def source_token(rows):
    if type(rows) is not list:return dict(ready=False,reason='SOURCE_LIST_NOT_READY')
    for i,r in enumerate(rows):
        if type(r) is dict and type(r.get('name')) is str and label_lead(r['name']):
            t=r.get('secondary_alias')
            return dict(ready=safe(t),reason='LITERAL_SECONDARY_ALIAS' if safe(t) else 'UNSAFE_OR_MISSING_SECONDARY_ALIAS',row_index=i,token=t)
    return dict(ready=False,reason='NO_PARENT_LABEL_LEAD')
def request_url(index,token):
    if type(index) is not int or index not in (0,1,2) or not safe(token):raise ValueError('index/token')
    if index==0:return BASE+'dmGetCollectionFieldInfo/'+token+'/json'
    term=TITLES[index-1].replace(' ','+');search=quote('title^'+term+'^exact^and',safe='')
    return BASE+'dmQuery/'+token+'/'+search+'/title/title/20/1/1/0/0/0/0/0/json'
def http_gate(r,url):
    s=r.get('stream');e=r.get('content_encoding','identity')
    return bool(r.get('status')==200 and r.get('url')==r.get('resolved_url')==url and r.get('content_type') in ('application/json','text/json','text/plain') and type(e) is str and e.casefold() in ('','identity') and r.get('error') is None and type(s) is dict and s.get('complete') is True and s.get('eof_seen') is True and s.get('termination')=='eof' and s.get('exception') is None and (s.get('declared_length_matches') is True or s.get('declared_length_matches') is None))
def stop_gate(r,body):
    if r.get('status') in (401,403,429) or r.get('content_type') in ('text/html','application/xhtml+xml') or body.lstrip().lower().startswith((b'<html',b'<!doctype html')):return 'ACCESS_OR_HTML_STOP'
    s=r.get('stream')
    if r.get('error') is not None or type(s) is not dict or s.get('complete') is not True or s.get('eof_seen') is not True or s.get('termination')!='eof' or s.get('exception') is not None or s.get('declared_length_matches') is False:return 'TRANSFER_NOT_READY_STOP'
    return None
def decimal(value):
    if type(value) is int and value>=0:return str(value)
    if type(value) is str and re.fullmatch('[0-9]+',value,re.ASCII):return value.lstrip('0') or '0'
    return None
def at_least(value,n):return len(value)>len(str(n)) or len(value)==len(str(n)) and value>=str(n)
def fields(v):
    if type(v) is not list or len(v)>500 or any(type(r) is not dict or any(type(r.get(k)) is not str or not r[k] for k in ('name','nick')) for r in v):return dict(P2='FIELD_SCHEMA_NOT_READY',title_field_ready=False)
    out=[dict(index=i,name=r['name'],nick=r['nick'],source_JSON_pointer='/'+str(i)) for i,r in enumerate(v)];hits=[r for r in out if r['nick']=='title']
    ready=len(hits)==1 and safe(hits[0]['nick'])
    return dict(P2='FIELD_SCHEMA_ONLY',title_field_ready=ready,field_count=len(out),fields=out,title_field_indices=[r['index'] for r in hits],visibility_config_uninterpreted=True)
def query(v):
    if type(v) is not dict or any(k in v for k in ['error','errcode']) or ('success' in v and v['success'] is not True):return dict(P2='QUERY_SCHEMA_NOT_READY',P3='NOT_READY')
    p=v.get('pager');rs=v.get('records')
    if type(p) is not dict or type(rs) is not list or len(rs)>20:return dict(P2='QUERY_SCHEMA_NOT_READY',P3='NOT_READY')
    ns=[decimal(p.get(k)) for k in ('start','maxrecs','total')]
    if any(n is None for n in ns) or not at_least(ns[1],1) or at_least(ns[1],21) or not at_least(ns[2],len(rs)):return dict(P2='QUERY_SCHEMA_NOT_READY',P3='NOT_READY')
    bad=[]
    for i,r in enumerate(rs):
        ptr=r.get('pointer') if type(r) is dict else None
        valid_ptr=(type(ptr) is int and ptr>=0) or (type(ptr) is str and re.fullmatch('[0-9]{1,10}',ptr,re.ASCII))
        if type(r) is not dict or any(type(r.get(k)) is not str or not r[k] for k in ('title','collection')) or not valid_ptr:bad.append(i)
    if bad:return dict(P2='QUERY_SCHEMA_NOT_READY',P3='NOT_READY',invalid_record_indices=bad)
    out=[dict(index=i,title=r['title'],collection=r['collection'],pointer=r['pointer'],locator_lead=r['title'].casefold() in [t.casefold() for t in TITLES] and r['collection'] in ('plutei','/plutei'),source_JSON_pointer='/records/'+str(i)) for i,r in enumerate(rs)]
    return dict(P2='QUERY_METADATA_SCHEMA_ONLY',P3='MODERN_LOCATOR_METADATA_LEAD_ONLY' if any(r['locator_lead'] for r in out) else 'NO_QUALIFIED_LOCATOR',pager_reported={k:p[k] for k in ('start','maxrecs','total')},records=out,returned_records=len(out),witness_identity=False)
def analyze(index,r,body,url):
    if not http_gate(r,url):return dict(P1='NOT_READY',P2='NOT_READY',reason='HTTP_OR_TRANSFER_NOT_READY',title_field_ready=False)
    if len(body)>CAP:return dict(P1='NOT_READY',P2='NOT_READY',reason='BODY_CAP_EXCEEDED',title_field_ready=False)
    try:v=strict_json(body)
    except (ValueError,UnicodeError,RecursionError,OverflowError):return dict(P1='NOT_READY',P2='NOT_READY',reason='STRICT_JSON_NOT_READY',title_field_ready=False)
    result=fields(v) if index==0 else query(v)
    return dict(P1='COMPLETE_JSON_ENTITY_ONLY',raw_source_preserves_all_fields_types_order_duplicates=True,**result)
