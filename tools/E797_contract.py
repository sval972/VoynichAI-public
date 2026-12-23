import re,json
from urllib.parse import urlsplit
from tools.E790_contract import source_token,safe,http_gate,stop_gate,CAP
from tools.E781_contract import strict_json
LABEL='XVII. Aristotelis Ars Notaria'
IDENT='IT:FI0100_Plutei_30.29_0016'
BASE='https://tecabml.contentdm.oclc.org/digital/bl/dmwebservices/index.php?q='
FIELDS=['title','identi','subjec','conten','descri','source','relati','creato','contri','date','datazi','rights','dmrecord','find']
def pointer_ok(v):return type(v) is int and v>=0 or type(v) is str and re.fullmatch('[0-9]{1,10}',v,re.ASCII) is not None
def file_ok(v):return type(v) is str and re.fullmatch('[A-Za-z0-9._-]{1,100}',v,re.ASCII) is not None and v.endswith('.url')
def selection(index,collections):
    token=source_token(collections)
    if not token.get('ready'):return dict(ready=False,reason='TOKEN_NOT_READY')
    if type(index) is not dict or index.get('P2')!='TREE_PAGE_SCHEMA_WITH_EMPTY_NODE_LABEL_ONLY' or not index.get('complete_index') or type(index.get('pages')) is not list:return dict(ready=False,reason='TREE_NOT_READY')
    for row in index['pages']:
        if type(row) is dict and type(row.get('pagetitle')) is str and row['pagetitle'].casefold()==LABEL.casefold():
            if not pointer_ok(row.get('pageptr')) or not file_ok(row.get('pagefile')):return dict(ready=False,reason='FIRST_LABEL_POINTER_OR_FILE_NOT_READY')
            return dict(ready=True,reason='FIRST_LITERAL_WORK_LABEL',token=token['token'],collection_row_index=token['row_index'],entry_index=row['index'],source_JSON_pointer=row['source_JSON_pointer'],title=row['pagetitle'],pointer=row['pageptr'],pointer_type=type(row['pageptr']).__name__,filename=row['pagefile'])
    return dict(ready=False,reason='NO_LITERAL_WORK_LABEL')
def request_url(i,t,v):
    if type(i) is not int or i not in (0,1) or not safe(t):raise ValueError('index/token')
    if i==0:
        if not pointer_ok(v):raise ValueError('pointer')
        return BASE+'dmGetItemInfo/'+t+'/'+str(v)+'/json'
    if not file_ok(v):raise ValueError('filename')
    return BASE+'dmGetItemUrl/'+t+'/'+v+'/json'
def metadata(v,s):
    if type(v) is not dict or any(k in v for k in ['error','errcode']) or ('success' in v and v['success'] is not True) or any(type(v.get(k)) is not str or not v[k] for k in ['title','find']):return dict(P2='WORK_METADATA_SCHEMA_NOT_READY',P3='NOT_READY',url_request_ready=False)
    d=v.get('dmrecord');valid=bool(pointer_ok(d));equal=(str(d).lstrip('0') or '0')==(str(s['pointer']).lstrip('0') or '0') if valid else None
    matches=dict(title_casefold=v['title'].casefold()==s['title'].casefold(),find_literal=v['find']==s['filename'],find_safe=file_ok(v['find']),dmrecord_present='dmrecord' in v,dmrecord_valid=valid,dmrecord_equal=equal)
    ready=all(matches[k] is True for k in matches)
    return dict(P2='WORK_DESCRIPTIVE_METADATA_SCHEMA_ONLY',P3='MATCHING_WORK_METADATA_ONLY' if ready else 'NOT_READY',url_request_ready=ready,matches=matches,dmrecord_reported=d,dmrecord_type=type(d).__name__,identi_present='identi' in v,identi_reported=v.get('identi'),identi_type=type(v.get('identi')).__name__,identi_equals_E792_token=v.get('identi')==IDENT if type(v.get('identi')) is str else None,witness_identity=False,complete_rules=False)
def url_item(v):
    if type(v) is not dict or any(k in v for k in ['error','errcode']) or ('success' in v and v['success'] is not True) or type(v.get('URL')) is not str or not v['URL']:return dict(P2='URL_ITEM_SCHEMA_NOT_READY',P3='NOT_READY')
    u=v['URL'];controls=any(ord(c)<32 or ord(c)==127 for c in u);backslash='\\' in u;space=' ' in u;parsed=None;error=None
    try:
        p=urlsplit(u);port=p.port;host=p.hostname
        parsed=dict(scheme=p.scheme,hostname=host,path=p.path,port=port,userinfo=p.username is not None or p.password is not None or '@' in p.netloc,off_root_hostname=host is not None and host.casefold()!='tecabml.contentdm.oclc.org',non_HTTPS=p.scheme!='https')
    except (ValueError,UnicodeError) as e:error=type(e).__name__
    ready=len(u)<=4096 and parsed is not None and parsed['scheme'] in ['http','https'] and bool(parsed['hostname']) and not parsed['userinfo'] and not controls and not backslash
    return dict(P2='URL_ITEM_SCHEMA_ONLY',P3='LITERAL_URL_METADATA_LEAD_ONLY' if ready else 'NOT_READY',URL_characters=len(u),original_control_flag=controls,original_backslash_flag=backslash,original_ASCII_space_flag=space,parsed=parsed,parse_error=error,destinations_followed=0,request_readiness_claimed=False)
def analyze(i,r,b,u,s):
    if not http_gate(r,u):return dict(P1='NOT_READY',P2='NOT_READY',P3='NOT_READY',reason='HTTP_OR_TRANSFER_NOT_READY')
    if len(b)>CAP:return dict(P1='NOT_READY',P2='NOT_READY',P3='NOT_READY',reason='BODY_CAP_EXCEEDED')
    try:v=strict_json(b)
    except (ValueError,UnicodeError,RecursionError,OverflowError):return dict(P1='NOT_READY',P2='NOT_READY',P3='NOT_READY',reason='STRICT_JSON_NOT_READY')
    return dict(P1='COMPLETE_JSON_ENTITY_ONLY',raw_source_preserves_all_fields_types_order_duplicates=True,**(metadata(v,s) if i==0 else url_item(v)))
def reading_payload(ma,m,ua,v):
    if ma.get('P1')!='COMPLETE_JSON_ENTITY_ONLY' or type(m) is not dict:return None,'METADATA_JSON_NOT_READY'
    out=dict(metadata={k:m[k] for k in FIELDS if k in m},URL=None,URL_read=False)
    if ua and ua.get('P1')=='COMPLETE_JSON_ENTITY_ONLY' and ua.get('P2')=='URL_ITEM_SCHEMA_ONLY':out.update(URL=v['URL'],URL_read=True)
    text=json.dumps(out,ensure_ascii=True,separators=(',',':'))
    return (text,None) if len(text)<=20000 else (None,'READING_BOUND_EXCEEDED')
