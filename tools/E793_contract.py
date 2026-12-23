import re
from urllib.parse import quote
from tools.E790_contract import source_token,fields,query,http_gate,stop_gate,CAP
from tools.E781_contract import strict_json
BASE='https://tecabml.contentdm.oclc.org/digital/bl/dmwebservices/index.php?q='
FIELDS=['title','identi','subjec','conten','descri','source','relati','creato','contri','date','datazi','rights','dmrecord','find']

def selection(collections,field_source,volume):
    t=source_token(collections)
    if not t.get('ready'):return dict(ready=False,reason='TOKEN_NOT_READY')
    if fields(field_source).get('P2')!='FIELD_SCHEMA_ONLY':return dict(ready=False,reason='FIELDS_NOT_READY')
    for nick in ['identi','title','subjec','conten','relati']:
        a=[d for d in field_source if d['nick']==nick]
        if len(a)!=1 or nick=='identi' and a[0]['name']!='Identificativo':return dict(ready=False,reason='FIELDS_NOT_READY')
    if type(volume) is not dict or type(volume.get('source')) is not str:return dict(ready=False,reason='CONTENTS_NOT_READY')
    for i,entry in enumerate(volume['source'].split('|')):
        m=re.fullmatch(r'([IVXLCDM]+)\. (Aristotelis Ars Notaria); (Aristoteles); \{(IT:FI0100_Plutei_30\.29_[0-9]{4})\}',entry,re.ASCII)
        if m:return dict(ready=True,reason='FIRST_LITERAL_COMPONENT_ENTRY',token=t['token'],collection_row_index=t['row_index'],entry_index=i,raw_entry=entry,displayed_numeral=m[1],title=m[2],author=m[3],identifier=m[4],braced_identifier='{'+m[4]+'}')
    return dict(ready=False,reason='NO_COMPONENT_ENTRY')

def request_url(index,token,value):
    from tools.E790_contract import safe
    if type(index) is not int or index not in (0,1) or not safe(token):raise ValueError('index/token')
    if index==0:
        if type(value) is not str or re.fullmatch(r'IT:FI0100_Plutei_30\.29_[0-9]{4}',value,re.ASCII) is None:raise ValueError('identifier')
        return BASE+'dmQuery/'+token+'/'+quote('identi^'+value+'^exact^and',safe='')+'/title!identi!subjec!conten!relati/title/20/1/1/0/0/0/0/0/json'
    if not ((type(value) is int and value>=0) or (type(value) is str and re.fullmatch('[0-9]{1,10}',value,re.ASCII))):raise ValueError('pointer')
    return BASE+'dmGetItemInfo/'+token+'/'+str(value)+'/json'

def component_query(v,identifier,title):
    a=query(v)
    if a['P2']!='QUERY_METADATA_SCHEMA_ONLY':return a
    bad=[i for i,r in enumerate(v['records']) if type(r.get('identi')) is not str or not r['identi']]
    if bad:return dict(P2='QUERY_SCHEMA_NOT_READY',P3='NOT_READY',invalid_identifier_indices=bad)
    for out,raw in zip(a['records'],v['records']):
        out.pop('locator_lead');out.update(identi=raw['identi'],component_lead=raw['identi']==identifier and raw['collection'] in ['plutei','/plutei'],title_casefold_equals_source=raw['title'].casefold()==title.casefold())
        for k in ['subjec','conten','relati']:
            if k in raw:out[k]=raw[k]
    lead=next((r for r in a['records'] if r['component_lead']),None)
    a['P3']='EXACT_COMPONENT_IDENTIFIER_LEAD_ONLY' if lead else 'NO_QUALIFIED_COMPONENT'
    a['selected_record_index']=lead['index'] if lead else None;a['selected_pointer']=lead['pointer'] if lead else None
    return a

def metadata(v,identifier,pointer):
    if type(v) is not dict or any(k in v for k in ['error','errcode']) or ('success' in v and v['success'] is not True) or any(type(v.get(k)) is not str or not v[k] for k in ['title','identi']):return dict(P2='METADATA_SCHEMA_NOT_READY',P3='NOT_READY')
    index=[]
    for k in FIELDS:
        row=dict(field=k,present=k in v,source_JSON_pointer='/'+k)
        if k in v:
            x=v[k];row['value_type']=type(x).__name__
            if type(x) is str:
                row['characters']=len(x)
                try:row.update(UTF8_bytes=len(x.encode('utf8')),UTF8_scalar_value_representable=True)
                except UnicodeError:row.update(UTF8_bytes=None,UTF8_scalar_value_representable=False)
                if k in ['title','descri','source']:row['literal_casefold_phrase_counts']={p:x.casefold().count(p) for p in ['ars notaria','ars notoria']}
        index.append(row)
    d=v.get('dmrecord');valid=(type(d) is int and d>=0) or (type(d) is str and re.fullmatch('[0-9]{1,10}',d,re.ASCII) is not None)
    relation=dict(present='dmrecord' in v,value=d,value_type=type(d).__name__,valid_decimal=bool(valid),equals_requested_pointer=(str(d).lstrip('0') or '0')==(str(pointer).lstrip('0') or '0') if valid else None)
    return dict(P2='DESCRIPTIVE_COMPONENT_METADATA_SCHEMA_ONLY',P3='EXACT_COMPONENT_METADATA_ONLY' if v['identi']==identifier else 'NOT_READY',scalar_field_index=index,dmrecord_relation=relation,witness_identity=False,complete_rules=False,old_to_modern_mapping='UNVERIFIED')

def analyze(index,r,body,url,identifier,title,pointer=None):
    if not http_gate(r,url):return dict(P1='NOT_READY',P2='NOT_READY',P3='NOT_READY',reason='HTTP_OR_TRANSFER_NOT_READY')
    if len(body)>CAP:return dict(P1='NOT_READY',P2='NOT_READY',P3='NOT_READY',reason='BODY_CAP_EXCEEDED')
    try:v=strict_json(body)
    except (ValueError,UnicodeError,RecursionError,OverflowError):return dict(P1='NOT_READY',P2='NOT_READY',P3='NOT_READY',reason='STRICT_JSON_NOT_READY')
    result=component_query(v,identifier,title) if index==0 else metadata(v,identifier,pointer)
    return dict(P1='COMPLETE_JSON_ENTITY_ONLY',raw_source_preserves_all_fields_types_order_duplicates=True,**result)
