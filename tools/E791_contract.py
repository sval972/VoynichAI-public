"""Final fixed shelfmark metadata test; no item or variant discovery."""
from urllib.parse import quote
from tools.E790_contract import source_token,fields,http_gate,stop_gate,query,CAP
from tools.E781_contract import strict_json
TERMS=['Plut.30.29','Plut. 30.29']

def selection(collections,metadata):
    s=source_token(collections)
    if not s['ready']:return dict(ready=False,reason='TOKEN_GATE_NOT_READY')
    f=fields(metadata)
    if f['P2']!='FIELD_SCHEMA_ONLY':return dict(ready=False,reason='FIELD_SOURCE_NOT_READY')
    for name,nick in [('Segnatura','subjec'),(None,'title'),(None,'relati')]:
        hits=[r for r in metadata if r['nick']==nick]
        if len(hits)!=1 or (name is not None and hits[0]['name']!=name):return dict(ready=False,reason='FIELD_SOURCE_NOT_READY')
    return dict(ready=True,reason='LITERAL_SOURCE_TOKEN_AND_FIELD',token=s['token'],collection_row_index=s['row_index'],field_row_index=next(i for i,r in enumerate(metadata) if r['nick']=='subjec'),field_nick='subjec')

def request_url(i,token):
    from tools.E790_contract import safe
    if type(i) is not int or i not in (0,1) or not safe(token):raise ValueError('index/token')
    component=quote('subjec^'+TERMS[i].replace(' ','+')+'^exact^and',safe='')
    return 'https://tecabml.contentdm.oclc.org/digital/bl/dmwebservices/index.php?q=dmQuery/'+token+'/'+component+'/title!subjec!relati/subjec/20/1/1/0/0/0/0/0/json'

def shelfmark_query(v):
    a=query(v)
    if a['P2']!='QUERY_METADATA_SCHEMA_ONLY':return a
    bad=[i for i,r in enumerate(v['records']) if type(r.get('subjec')) is not str or not r['subjec']]
    if bad:return dict(P2='QUERY_SCHEMA_NOT_READY',P3='NOT_READY',invalid_shelfmark_indices=bad)
    for out,r in zip(a['records'],v['records']):
        out['subjec']=r['subjec'];out['locator_lead']=r['subjec'].casefold() in [t.casefold() for t in TERMS] and r['collection'] in ('plutei','/plutei')
    a['P3']='MODERN_LOCATOR_METADATA_LEAD_ONLY' if any(r['locator_lead'] for r in a['records']) else 'NO_QUALIFIED_LOCATOR'
    a['returned_fields_may_be_truncated']=True
    return a

def analyze(r,body,url):
    if not http_gate(r,url):return dict(P1='NOT_READY',P2='NOT_READY',reason='HTTP_OR_TRANSFER_NOT_READY')
    if len(body)>CAP:return dict(P1='NOT_READY',P2='NOT_READY',reason='BODY_CAP_EXCEEDED')
    try:v=strict_json(body)
    except (ValueError,UnicodeError,RecursionError,OverflowError):return dict(P1='NOT_READY',P2='NOT_READY',reason='STRICT_JSON_NOT_READY')
    return dict(P1='COMPLETE_JSON_ENTITY_ONLY',raw_source_preserves_all_fields_types_order_duplicates=True,**shelfmark_query(v))
