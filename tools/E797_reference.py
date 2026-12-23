import json,re
from urllib.parse import urlsplit
from tools.E790_reference import reference_token,valid_token,accepted_http,reference_stop
from tools.E781_reference import decode
from tools.E792_reference import ptr_ok
def file_ok(x):return isinstance(x,str) and 1<=len(x)<=100 and all(c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789._-' for c in x) and x.endswith('.url')
def select(index,collections):
    t=reference_token(collections)
    if not t.get('ready'):return dict(ready=False,reason='TOKEN_NOT_READY')
    if not isinstance(index,dict) or index.get('P2')!='TREE_PAGE_SCHEMA_WITH_EMPTY_NODE_LABEL_ONLY' or not index.get('complete_index') or not isinstance(index.get('pages'),list):return dict(ready=False,reason='TREE_NOT_READY')
    row=next((r for r in index['pages'] if isinstance(r,dict) and isinstance(r.get('pagetitle'),str) and r['pagetitle'].casefold()=='xvii. aristotelis ars notaria'),None)
    if row is None:return dict(ready=False,reason='NO_LITERAL_WORK_LABEL')
    if not ptr_ok(row.get('pageptr')) or not file_ok(row.get('pagefile')):return dict(ready=False,reason='FIRST_LABEL_POINTER_OR_FILE_NOT_READY')
    return dict(ready=True,reason='FIRST_LITERAL_WORK_LABEL',token=t['token'],collection_row_index=t['row_index'],entry_index=row['index'],source_JSON_pointer=row['source_JSON_pointer'],title=row['pagetitle'],pointer=row['pageptr'],pointer_type=type(row['pageptr']).__name__,filename=row['pagefile'])
def url(i,t,v):
    if type(i)!=int or i not in [0,1] or not valid_token(t):raise ValueError('index/token')
    if i==0 and not ptr_ok(v) or i==1 and not file_ok(v):raise ValueError('pointer/filename')
    method=['dmGetItemInfo','dmGetItemUrl'][i]
    return f'https://tecabml.contentdm.oclc.org/digital/bl/dmwebservices/index.php?q={method}/{t}/{v}/json'
def metadata(v,s):
    if not isinstance(v,dict) or 'error' in v or 'errcode' in v or ('success' in v and v['success'] is not True) or any(not isinstance(v.get(k),str) or not v[k] for k in ['title','find']):return dict(P2='WORK_METADATA_SCHEMA_NOT_READY',P3='NOT_READY',url_request_ready=False)
    d=v.get('dmrecord');valid=bool(ptr_ok(d));equal=(str(d).lstrip('0') or '0')==(str(s['pointer']).lstrip('0') or '0') if valid else None
    checks=dict(title_casefold=v['title'].casefold()==s['title'].casefold(),find_literal=v['find']==s['filename'],find_safe=file_ok(v['find']),dmrecord_present='dmrecord' in v,dmrecord_valid=valid,dmrecord_equal=equal)
    ready=all(x is True for x in checks.values());ident=v.get('identi')
    return dict(P2='WORK_DESCRIPTIVE_METADATA_SCHEMA_ONLY',P3='MATCHING_WORK_METADATA_ONLY' if ready else 'NOT_READY',url_request_ready=ready,matches=checks,dmrecord_reported=d,dmrecord_type=type(d).__name__,identi_present='identi' in v,identi_reported=ident,identi_type=type(ident).__name__,identi_equals_E792_token=ident=='IT:FI0100_Plutei_30.29_0016' if isinstance(ident,str) else None,witness_identity=False,complete_rules=False)
def url_item(v):
    if not isinstance(v,dict) or 'error' in v or 'errcode' in v or ('success' in v and v['success'] is not True) or not isinstance(v.get('URL'),str) or len(v['URL'])==0:return dict(P2='URL_ITEM_SCHEMA_NOT_READY',P3='NOT_READY')
    text=v['URL'];controls=any(c in ''.join(chr(i) for i in range(32))+chr(127) for c in text);bs=chr(92) in text;space=' ' in text;parsed=None;error=None
    try:
        result=urlsplit(text);port=result.port;host=result.hostname
        parsed=dict(scheme=result.scheme,hostname=host,path=result.path,port=port,userinfo=result.username is not None or result.password is not None or '@' in result.netloc,off_root_hostname=host is not None and host.casefold()!='tecabml.contentdm.oclc.org',non_HTTPS=result.scheme!='https')
    except (ValueError,UnicodeError) as e:error=type(e).__name__
    ok=len(text)<=4096 and parsed is not None and parsed['scheme'] in ('http','https') and bool(parsed['hostname']) and not parsed['userinfo'] and not controls and not bs
    return dict(P2='URL_ITEM_SCHEMA_ONLY',P3='LITERAL_URL_METADATA_LEAD_ONLY' if ok else 'NOT_READY',URL_characters=len(text),original_control_flag=controls,original_backslash_flag=bs,original_ASCII_space_flag=space,parsed=parsed,parse_error=error,destinations_followed=0,request_readiness_claimed=False)
def inspect(i,r,b,u,s):
    if not accepted_http(r,u):return dict(P1='NOT_READY',P2='NOT_READY',P3='NOT_READY',reason='HTTP_OR_TRANSFER_NOT_READY')
    if len(b)>2097152:return dict(P1='NOT_READY',P2='NOT_READY',P3='NOT_READY',reason='BODY_CAP_EXCEEDED')
    try:v=decode(b)
    except (ValueError,UnicodeError,RecursionError,OverflowError):return dict(P1='NOT_READY',P2='NOT_READY',P3='NOT_READY',reason='STRICT_JSON_NOT_READY')
    return dict(P1='COMPLETE_JSON_ENTITY_ONLY',raw_source_preserves_all_fields_types_order_duplicates=True,**(metadata(v,s) if i==0 else url_item(v)))
def payload(ma,m,ua,v):
    if ma.get('P1')!='COMPLETE_JSON_ENTITY_ONLY' or not isinstance(m,dict):return None,'METADATA_JSON_NOT_READY'
    fields=('title','identi','subjec','conten','descri','source','relati','creato','contri','date','datazi','rights','dmrecord','find')
    out=dict(metadata={k:m[k] for k in fields if k in m},URL=None,URL_read=False)
    if ua and ua.get('P1')=='COMPLETE_JSON_ENTITY_ONLY' and ua.get('P2')=='URL_ITEM_SCHEMA_ONLY':out['URL']=v['URL'];out['URL_read']=True
    text=json.dumps(out,ensure_ascii=True,separators=(',',':'))
    if len(text)>20000:return None,'READING_BOUND_EXCEEDED'
    return text,None
