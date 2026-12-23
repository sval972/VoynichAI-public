"""Separate E787 checker predicates; imports no producer or runner."""
import re
from urllib.parse import quote_plus
from tools.E781_reference import decode,has_error,texts
def expected_query(index):
    if type(index)!=int or index not in (0,1,2):raise ValueError('index')
    q=('title:stenographiesystem* AND mediatype:texts','creator:mentz AND mediatype:texts','title:korrespondenzbl* AND date:1912 AND mediatype:texts')[index]
    pairs=[('q',q)]+[('fl[]',x) for x in ('identifier','title','date','year','volume','creator','mediatype')]+[('sort[]','identifier asc'),('rows','50'),('page','1'),('output','json')]
    return 'https://archive.org/advancedsearch.php?'+'&'.join(quote_plus(k)+'='+quote_plus(v) for k,v in pairs)
def lead(value):
    values=texts(value)
    if values is None:return False
    for s in values:
        s=s.casefold()
        if 'stenographiesystem' in s:return True
        if 'stenograph' in s and ('mittelalter' in s or 'korrespondenzbl' in s):return True
    return False
def inspect_catalogue(raw):
    try:o=decode(raw)
    except (ValueError,UnicodeError):return {'admitted':False,'reason':'JSON_NOT_READY'}
    if not isinstance(o,dict) or has_error(o):return {'admitted':False,'reason':'OBJECT_OR_ERROR_NOT_READY'}
    h=o.get('responseHeader');r=o.get('response')
    if not isinstance(h,dict) or type(h.get('status'))!=int or h['status']!=0 or not isinstance(r,dict):return {'admitted':False,'reason':'SCHEMA_NOT_READY'}
    n=r.get('numFound');s=r.get('start');ds=r.get('docs')
    if type(n)!=int or n<0 or type(s)!=int or s!=0 or not isinstance(ds,list) or len(ds)>50 or n<len(ds):return {'admitted':False,'reason':'BOUNDS_NOT_READY'}
    return dict(admitted=True,reason='CATALOGUE_JSON_ONLY',numFound=n,start=s,echoed_parameters=h.get('params'),docs=ds)
def select_records(slots):
    if not isinstance(slots,list) or len(slots)!=3:raise ValueError('slots')
    records=[];selected=[];eligible=[]
    for qi,slot in enumerate(slots):
        if not slot.get('admitted'):continue
        for idx,d in enumerate(slot['docs']):
            identity=d.get('identifier') if isinstance(d,dict) else None
            if not isinstance(d,dict):label='NOT_OBJECT'
            elif not isinstance(identity,str) or re.fullmatch('[A-Za-z0-9._-]{1,100}',identity,flags=re.ASCII) is None:label='UNSAFE_OR_AMBIGUOUS_IDENTIFIER'
            elif not lead(d.get('title')):label='TITLE_NOT_QUALIFIED'
            elif identity in eligible:label='DUPLICATE_IDENTIFIER'
            else:
                eligible.append(identity)
                label='SELECTED' if len(selected)<3 else 'AFTER_FIRST_THREE'
                if label=='SELECTED':selected.append(identity)
            records.append(dict(query_index=qi,index=idx,identifier=identity,reason=label,raw=d))
    return dict(selected=selected,records=records)
def identity_evidence(m):
    ts=texts(m.get('title'));cs=texts(m.get('creator'))
    work=False;serial=False
    for s in ts or []:
        t=s.casefold();work=work or all(z in t for z in ('zwei','stenographiesystem','mittelalter'))
        serial=serial or ('korrespondenzbl' in t and 'stenograph' in t)
    author=any(re.search('(?i)\\bMentz\\b',s) is not None for s in cs or [])
    ys=[];bad=False
    for field in ('year','date'):
        if field not in m:continue
        raw=m[field];seq=raw if isinstance(raw,list) else [raw]
        if len(seq)==0:bad=True
        for x in seq:
            if field=='year' and type(x)==int and x>=1000 and x<=9999:ys.append(str(x));continue
            if not isinstance(x,str):bad=True;continue
            a=re.fullmatch('[0-9]{4}',x) if field=='year' else re.match(r'([0-9]{4})(?:\b|[-/])',x)
            if a is None:bad=True
            else:ys.append(a[0] if field=='year' else a[1])
    good=bool(ys and not bad and all(x=='1912' for x in ys))
    place=any('dresden' in s.casefold() for k in ('creator','publisher','description') for s in (texts(m.get(k)) or []))
    checks=dict(work_title=bool(work),creator_Mentz=bool(author),explicit_year_1912=good,serial_title=bool(serial),Dresden_literal=place,year_values=ys,year_unknown=bad)
    label='LEAD_OR_UNKNOWN'
    if serial and good and place:label='DRESDEN_SERIAL_CONTAINER_METADATA_ONLY'
    if work and author and good:label='WORK_METADATA_ONLY'
    return label,checks
def inspect_metadata(raw,identity):
    try:o=decode(raw)
    except (ValueError,UnicodeError):return dict(admitted=False,reason='JSON_NOT_READY')
    if not isinstance(o,dict) or has_error(o):return dict(admitted=False,reason='OBJECT_OR_ERROR_NOT_READY')
    m=o.get('metadata');fs=o.get('files')
    if not isinstance(m,dict) or not isinstance(m.get('identifier'),str) or m['identifier']!=identity or not isinstance(fs,list) or not all(isinstance(f,dict) for f in fs):return dict(admitted=False,reason='METADATA_SCHEMA_OR_ID_NOT_READY')
    label,checks=identity_evidence(m);pdf=[]
    for i,f in enumerate(fs):
        if (isinstance(f.get('name'),str) and f['name'].casefold().endswith('.pdf')) or (isinstance(f.get('format'),str) and 'pdf' in f['format'].casefold()):pdf.append(dict(index=i,raw=f))
    return dict(admitted=True,reason=label,identifier=identity,checks=checks,raw_metadata=m,all_files=fs,pdf_like_files=pdf,physical_article_or_rule_verified=False)
