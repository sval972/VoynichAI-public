from tools.E790_reference import reference_token,reference_fields,reference_query,valid_token,accepted_http,reference_stop
from tools.E781_reference import decode
from tools.E792_reference import ptr_ok

def select(collections,fields,volume):
    t=reference_token(collections)
    if not t.get('ready'):return dict(ready=False,reason='TOKEN_NOT_READY')
    if reference_fields(fields).get('P2')!='FIELD_SCHEMA_ONLY':return dict(ready=False,reason='FIELDS_NOT_READY')
    for key in ('identi','title','subjec','conten','relati'):
        matches=[d for d in fields if d['nick']==key]
        if len(matches)!=1 or key=='identi' and matches[0]['name']!='Identificativo':return dict(ready=False,reason='FIELDS_NOT_READY')
    if not isinstance(volume,dict) or not isinstance(volume.get('source'),str):return dict(ready=False,reason='CONTENTS_NOT_READY')
    for i,entry in enumerate(volume['source'].split('|')):
        parts=entry.split('; ')
        if len(parts)!=3 or parts[1]!='Aristoteles':continue
        heading=parts[0].split('. ',1)
        if len(heading)!=2 or not heading[0] or any(c not in 'IVXLCDM' for c in heading[0]) or heading[1]!='Aristotelis Ars Notaria':continue
        text=parts[2]
        if not text.startswith('{') or not text.endswith('}'):continue
        ident=text[1:-1];stem='IT:FI0100_Plutei_30.29_'
        if not ident.startswith(stem) or len(ident)!=len(stem)+4 or any(c not in '0123456789' for c in ident[len(stem):]):continue
        return dict(ready=True,reason='FIRST_LITERAL_COMPONENT_ENTRY',token=t['token'],collection_row_index=t['row_index'],entry_index=i,raw_entry=entry,displayed_numeral=heading[0],title=heading[1],author=parts[1],identifier=ident,braced_identifier=text)
    return dict(ready=False,reason='NO_COMPONENT_ENTRY')

def url(i,t,v):
    if type(i)!=int or i not in [0,1] or not valid_token(t):raise ValueError('index/token')
    base='https://tecabml.contentdm.oclc.org/digital/bl/dmwebservices/index.php?q='
    if i==1:
        if not ptr_ok(v):raise ValueError('pointer')
        return base+f'dmGetItemInfo/{t}/{v}/json'
    stem='IT:FI0100_Plutei_30.29_'
    if not isinstance(v,str) or not v.startswith(stem) or len(v)!=len(stem)+4 or any(c not in '0123456789' for c in v[len(stem):]):raise ValueError('identifier')
    component='identi%5EIT%3AFI0100_Plutei_30.29_'+v[len(stem):]+'%5Eexact%5Eand'
    return base+f'dmQuery/{t}/{component}/title!identi!subjec!conten!relati/title/20/1/1/0/0/0/0/0/json'

def query(v,identifier,title):
    out=reference_query(v)
    if out['P2']!='QUERY_METADATA_SCHEMA_ONLY':return out
    bad=[i for i,d in enumerate(v['records']) if not isinstance(d.get('identi'),str) or not d['identi']]
    if bad:return dict(P2='QUERY_SCHEMA_NOT_READY',P3='NOT_READY',invalid_identifier_indices=bad)
    chosen=None
    for i,d in enumerate(v['records']):
        row=out['records'][i];del row['locator_lead'];row['identi']=d['identi'];row['component_lead']=d['identi']==identifier and d['collection'] in ['/plutei','plutei'];row['title_casefold_equals_source']=d['title'].casefold()==title.casefold()
        for field in ('subjec','conten','relati'):
            if field in d:row[field]=d[field]
        if chosen is None and row['component_lead']:chosen=row
    out.update(P3='EXACT_COMPONENT_IDENTIFIER_LEAD_ONLY' if chosen else 'NO_QUALIFIED_COMPONENT',selected_record_index=chosen['index'] if chosen else None,selected_pointer=chosen['pointer'] if chosen else None)
    return out

def metadata(v,identifier,pointer):
    if not isinstance(v,dict) or 'error' in v or 'errcode' in v or ('success' in v and v['success'] is not True) or any(not isinstance(v.get(k),str) or not v[k] for k in ['title','identi']):return dict(P2='METADATA_SCHEMA_NOT_READY',P3='NOT_READY')
    rows=[]
    for field in ('title','identi','subjec','conten','descri','source','relati','creato','contri','date','datazi','rights','dmrecord','find'):
        d=dict(field=field,present=field in v,source_JSON_pointer='/'+field)
        if field in v:
            x=v[field];d['value_type']=type(x).__name__
            if isinstance(x,str):
                d['characters']=len(x)
                try:n=len(x.encode('utf-8'));ok=True
                except UnicodeError:n=None;ok=False
                d.update(UTF8_bytes=n,UTF8_scalar_value_representable=ok)
                if field in ['title','descri','source']:d['literal_casefold_phrase_counts']={p:len(x.casefold().split(p))-1 for p in ['ars notaria','ars notoria']}
        rows.append(d)
    d=v.get('dmrecord');valid=bool(ptr_ok(d));equal=((str(d).lstrip('0') or '0')==(str(pointer).lstrip('0') or '0')) if valid else None
    relation=dict(present='dmrecord' in v,value=d,value_type=type(d).__name__,valid_decimal=valid,equals_requested_pointer=equal)
    return dict(P2='DESCRIPTIVE_COMPONENT_METADATA_SCHEMA_ONLY',P3='EXACT_COMPONENT_METADATA_ONLY' if v['identi']==identifier else 'NOT_READY',scalar_field_index=rows,dmrecord_relation=relation,witness_identity=False,complete_rules=False,old_to_modern_mapping='UNVERIFIED')

def inspect(i,r,b,u,identifier,title,pointer=None):
    if not accepted_http(r,u):return dict(P1='NOT_READY',P2='NOT_READY',P3='NOT_READY',reason='HTTP_OR_TRANSFER_NOT_READY')
    if len(b)>2097152:return dict(P1='NOT_READY',P2='NOT_READY',P3='NOT_READY',reason='BODY_CAP_EXCEEDED')
    try:v=decode(b)
    except (ValueError,UnicodeError,RecursionError,OverflowError):return dict(P1='NOT_READY',P2='NOT_READY',P3='NOT_READY',reason='STRICT_JSON_NOT_READY')
    return dict(P1='COMPLETE_JSON_ENTITY_ONLY',raw_source_preserves_all_fields_types_order_duplicates=True,**(query(v,identifier,title) if i==0 else metadata(v,identifier,pointer)))
