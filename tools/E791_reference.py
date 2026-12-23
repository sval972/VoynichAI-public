"""Separate selection/URI/shelfmark discriminator, reusing old reference parsers."""
from tools.E790_reference import reference_token,reference_fields,valid_token,reference_query,accepted_http,reference_stop
from tools.E781_reference import decode

def select(rows,fields):
    token=reference_token(rows)
    if not token.get('ready'):return {'ready':False,'reason':'TOKEN_GATE_NOT_READY'}
    if reference_fields(fields).get('P2')!='FIELD_SCHEMA_ONLY':return {'ready':False,'reason':'FIELD_SOURCE_NOT_READY'}
    for nick,label in [('subjec','Segnatura'),('title',None),('relati',None)]:
        ix=[i for i,d in enumerate(fields) if d['nick']==nick]
        if len(ix)!=1 or label is not None and fields[ix[0]]['name']!=label:return {'ready':False,'reason':'FIELD_SOURCE_NOT_READY'}
    return dict(ready=True,reason='LITERAL_SOURCE_TOKEN_AND_FIELD',token=token['token'],collection_row_index=token['row_index'],field_row_index=[i for i,d in enumerate(fields) if d['nick']=='subjec'][0],field_nick='subjec')

def url(i,t):
    if type(i)!=int or i not in [0,1] or not valid_token(t):raise ValueError('index/token')
    term=['subjec%5EPlut.30.29%5Eexact%5Eand','subjec%5EPlut.%2B30.29%5Eexact%5Eand'][i]
    return 'https://tecabml.contentdm.oclc.org/digital/bl/dmwebservices/index.php?q=dmQuery/'+t+'/'+term+'/title!subjec!relati/subjec/20/1/1/0/0/0/0/0/json'

def records(v):
    result=reference_query(v)
    if result['P2']!='QUERY_METADATA_SCHEMA_ONLY':return result
    bad=[]
    for i,d in enumerate(v['records']):
        if not isinstance(d.get('subjec'),str) or len(d['subjec'])==0:bad.append(i)
    if bad:return dict(P2='QUERY_SCHEMA_NOT_READY',P3='NOT_READY',invalid_shelfmark_indices=bad)
    for i,d in enumerate(v['records']):
        result['records'][i]['subjec']=d['subjec']
        result['records'][i]['locator_lead']=d['subjec'].casefold() in ['plut.30.29','plut. 30.29'] and d['collection'] in ['/plutei','plutei']
    result['P3']='MODERN_LOCATOR_METADATA_LEAD_ONLY' if any(d['locator_lead'] for d in result['records']) else 'NO_QUALIFIED_LOCATOR'
    result['returned_fields_may_be_truncated']=True
    return result

def inspect(r,b,u):
    if not accepted_http(r,u):return dict(P1='NOT_READY',P2='NOT_READY',reason='HTTP_OR_TRANSFER_NOT_READY')
    if len(b)>2097152:return dict(P1='NOT_READY',P2='NOT_READY',reason='BODY_CAP_EXCEEDED')
    try:v=decode(b)
    except (ValueError,UnicodeError,RecursionError,OverflowError):return dict(P1='NOT_READY',P2='NOT_READY',reason='STRICT_JSON_NOT_READY')
    return dict(P1='COMPLETE_JSON_ENTITY_ONLY',raw_source_preserves_all_fields_types_order_duplicates=True,**records(v))
