"""Separate new query/selection checks; no E788 producer imports."""
import re
from urllib.parse import quote_plus
from tools.E781_reference import texts
from tools.E787_reference import inspect_catalogue,inspect_metadata,identity_evidence
def expected_query(i):
    if type(i)!=int or i not in (0,1,2):raise ValueError('index')
    q=('creator:(arthur AND mentz) AND mediatype:texts','title:korrespondenzbl* AND mediatype:texts','title:stenograph* AND title:mittelalter* AND mediatype:texts')[i]
    ps=[('q',q)]+[('fl[]',s) for s in ('identifier','title','date','year','volume','creator','mediatype')]+[('sort[]','identifier asc'),('rows','50'),('page','1'),('output','json')]
    return 'https://archive.org/advancedsearch.php?'+'&'.join(quote_plus(k)+'='+quote_plus(v) for k,v in ps)
def lead(d):
    if not isinstance(d,dict):return False
    xs=texts(d.get('title'))
    if xs is None:return False
    for t in xs:
        if 'stenograph' in t.casefold() and 'mittelalter' in t.casefold():return True
    serial=any('korrespondenzbl' in x.casefold() and 'stenograph' in x.casefold() for x in xs)
    raw=d.get('volume');vs=raw if isinstance(raw,list) else [raw]
    good=len(vs)>0
    for x in vs:
        if type(x)==int and x in [57,67]:continue
        if isinstance(x,str) and x in ['57','67']:continue
        good=False
    return bool(serial and (good or identity_evidence(d)[1]['explicit_year_1912']))
def select_records(slots):
    if not isinstance(slots,list) or len(slots)!=3:raise ValueError('slots')
    selected=[];records=[];seen=[]
    for q,slot in enumerate(slots):
        if not slot.get('admitted'):continue
        for i,d in enumerate(slot['docs']):
            identity=d.get('identifier') if isinstance(d,dict) else None
            if not isinstance(d,dict):label='NOT_OBJECT'
            elif not isinstance(identity,str) or re.fullmatch('[A-Za-z0-9._-]{1,100}',identity,flags=re.ASCII) is None:label='UNSAFE_OR_AMBIGUOUS_IDENTIFIER'
            elif identity in ('bub_gb_PHEVAAAAYAAJ','hufigkeitswrter00kaedgoog'):label='PREVIOUSLY_CHECKED_COPY_EXCLUDED'
            elif not lead(d):label='TITLE_OR_YEAR_VOLUME_NOT_QUALIFIED'
            elif identity in seen:label='DUPLICATE_IDENTIFIER'
            else:
                seen.append(identity);label='SELECTED' if len(selected)<3 else 'AFTER_FIRST_THREE'
                if label=='SELECTED':selected.append(identity)
            records.append(dict(query_index=q,index=i,identifier=identity,reason=label,raw=d))
    return dict(selected=selected,records=records)
