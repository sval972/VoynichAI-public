"""Independent selector implementation; no producer interpretation import."""
import json,re,math
LIMIT=524288
def unique(entries):
    if len({k for k,v in entries})!=len(entries):raise ValueError('duplicate')
    return dict(entries)
def invalid_constant(c):raise ValueError('nonfinite')
def verify_scalar_tree(value):
    pending=[value]
    while pending:
        z=pending.pop()
        if type(z)==str and any(55296<=ord(ch)<=57343 for ch in z):raise ValueError('surrogate')
        if type(z)==float and not math.isfinite(z):raise ValueError('float overflow')
        if type(z)==dict:pending.extend(z.keys());pending.extend(z.values())
        elif type(z)==list:pending.extend(z)
def words(value):
    seq=[value]if isinstance(value,str)else value
    if type(seq)!=list or len(seq)>10:return None
    count=0
    for s in seq:
        if type(s)!=str or len(s)>512:return None
        count+=len(s)
    return seq if count<=2048 else None
def retained(value):
    encoded=json.dumps(value,separators=(',',':'),ensure_ascii=True,allow_nan=False)
    if len(encoded)>4096:return dict(omitted='FULL_FIELD_LIMIT_RAW_PRESERVED')
    return value
def normalize(payload):
    if not isinstance(payload,bytes)or len(payload)>LIMIT:raise ValueError('cap')
    root=json.JSONDecoder(object_pairs_hook=unique,parse_constant=invalid_constant).decode(payload.decode('utf-8'))
    verify_scalar_tree(root)
    if type(root)!=dict:raise ValueError('root')
    header=root.get('responseHeader');reply=root.get('response')
    if type(header)!=dict or type(header.get('status'))!=int or header['status']!=0 or type(reply)!=dict:raise ValueError('status')
    total=reply.get('numFound');first=reply.get('start');items=reply.get('docs')
    if type(total)!=int or total<0 or type(first)!=int or first!=0 or type(items)!=list or len(items)>10 or len(items)>total:raise ValueError('shape')
    output=[];eligible=[];chosen=None
    for pos in range(len(items)):
        record=items[pos]
        if type(record)!=dict:output.append({'index':pos,'identifier':None,'reason':'NOT_OBJECT','metadata':None});continue
        key=record.get('identifier');year=record.get('year');actual_year=None
        if type(year)==int:actual_year=year
        if type(year)==str and len(year)==4 and all('0'<=c<='9'for c in year):actual_year=int(year)
        title_values=words(record.get('title'));creator_values=words(record.get('creator'))
        if type(key)!=str or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,99}',key):why='UNSAFE_IDENTIFIER'
        elif record.get('mediatype')!='texts':why='MEDIATYPE_NOT_TEXTS'
        elif actual_year is None or actual_year<1700 or actual_year>1900:why='YEAR_NOT_EXPLICIT_1700_1900'
        elif title_values is None or not any(re.search(r'\bamerican\s+medicinal\s+plants\b',s,flags=re.IGNORECASE)is not None for s in title_values):why='TITLE_NOT_QUALIFIED'
        elif creator_values is None or not any(re.search(r'\bMillspaugh\b',s,flags=re.IGNORECASE)is not None for s in creator_values):why='CREATOR_NOT_QUALIFIED'
        elif key in eligible:why='DUPLICATE_IDENTIFIER'
        else:
            eligible.append(key)
            if chosen is None:chosen=key;why='SELECTED'
            else:why='ELIGIBLE_NOT_SELECTED'
        meta={}
        for field in ['title','creator','year','date','volume','collection','mediatype']:meta[field]=retained(record.get(field))
        output.append({'index':pos,'identifier':key if type(key)==str and len(key)<=100 else None,'reason':why,'metadata':meta})
    return {'numFound_source_assertion':total,'start':0,'records':output,'selected_identifier':chosen,
        'eligible_unique_identifiers':len(eligible),'echoed_parameters':retained(header.get('params')),
        'stage':'CANDIDATE_IDENTIFIER_ONLY','source_independence_edition_labels_and_model_overlap':'UNKNOWN'}
