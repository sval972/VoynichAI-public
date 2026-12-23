"""E788 request and lead predicates; unchanged E787 schema/identity gates."""
import re
from urllib.parse import urlencode
from tools.E781_contract import FIELDS,strings
from tools.E787_contract import catalogue,metadata,target
QS=['creator:(arthur AND mentz) AND mediatype:texts','title:korrespondenzbl* AND mediatype:texts','title:stenograph* AND title:mittelalter* AND mediatype:texts']
EXCLUDED={'bub_gb_PHEVAAAAYAAJ','hufigkeitswrter00kaedgoog'}
def query_url(i):
    if type(i) is not int or not 0<=i<3:raise ValueError('query index')
    return 'https://archive.org/advancedsearch.php?'+urlencode([('q',QS[i])]+[('fl[]',f) for f in FIELDS]+[('sort[]','identifier asc'),('rows','50'),('page','1'),('output','json')])
def lead(d):
    if type(d) is not dict:return False
    ts=strings(d.get('title'))
    if ts is None:return False
    titles=[x.casefold() for x in ts]
    if any('stenograph' in s and 'mittelalter' in s for s in titles):return True
    serial=any('korrespondenzbl' in s and 'stenograph' in s for s in titles)
    v=d.get('volume');vs=v if type(v) is list else [v]
    volume=bool(vs and all((type(x) is int and x in (57,67)) or (type(x) is str and x in ('57','67')) for x in vs))
    return serial and (target(d)[1]['explicit_year_1912'] or volume)
def choose(slots):
    if type(slots) is not list or len(slots)!=3:raise ValueError('three slots')
    out=[];chosen=[];seen=set()
    for qi,s in enumerate(slots):
        if not s.get('admitted'):continue
        for idx,d in enumerate(s['docs']):
            identity=d.get('identifier') if type(d) is dict else None
            if type(d) is not dict:reason='NOT_OBJECT'
            elif type(identity) is not str or not re.fullmatch(r'[A-Za-z0-9._-]{1,100}',identity,re.ASCII):reason='UNSAFE_OR_AMBIGUOUS_IDENTIFIER'
            elif identity in EXCLUDED:reason='PREVIOUSLY_CHECKED_COPY_EXCLUDED'
            elif not lead(d):reason='TITLE_OR_YEAR_VOLUME_NOT_QUALIFIED'
            elif identity in seen:reason='DUPLICATE_IDENTIFIER'
            else:
                seen.add(identity)
                if len(chosen)<3:chosen.append(identity);reason='SELECTED'
                else:reason='AFTER_FIRST_THREE'
            out.append(dict(query_index=qi,index=idx,identifier=identity,reason=reason,raw=d))
    return dict(selected=chosen,records=out)
