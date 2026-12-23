import re
from urllib.parse import urlencode
from tools.E781_contract import FIELDS,SAFE,title_hermes
QUERIES=['title:hermes AND volume:8 AND mediatype:texts','title:hermes AND date:1873 AND mediatype:texts']
def query_url(index):
    if type(index) is not int or index not in [0,1]:raise ValueError('query index')
    pairs=[('q',QUERIES[index])]+[('fl[]',f) for f in FIELDS]+[('sort[]','identifier asc'),('rows','50'),('page','1'),('output','json')]
    return 'https://archive.org/advancedsearch.php?'+urlencode(pairs)
def target_evidence(record):
    def seq(value):return value if type(value) is list else [] if value is None else [value]
    volumes=seq(record.get('volume'))
    volume_ok=bool(volumes and all((type(v) is int and v==8) or (type(v) is str and v.strip().lower() in ['8','viii']) for v in volumes))
    years=seq(record.get('year'))
    year_ok=bool(years and all((type(v) is int and v in [1873,1874]) or (type(v) is str and re.fullmatch(r'\s*(1873|1874)\s*',v)) for v in years))
    dates=seq(record.get('date'))
    date_ok=bool(dates and all(type(v) is str and re.match(r'^\s*(1873|1874)(?:\b|[-/])',v) for v in dates))
    return volume_ok or year_ok or date_ok
def choose(analyses):
    if len(analyses)!=2:raise ValueError('exactly two query slots')
    selected=[];seen=set();ledger=[]
    for query,analysis in enumerate(analyses):
        if not analysis.get('admitted'):continue
        for row in analysis['records']:
            d=row['raw'];identity=d.get('identifier') if type(d) is dict else None
            if type(d) is not dict:reason='NOT_OBJECT'
            elif type(identity) is not str or not SAFE.fullmatch(identity):reason='UNSAFE_OR_AMBIGUOUS_IDENTIFIER'
            elif not title_hermes(d.get('title')):reason='TITLE_NOT_QUALIFIED'
            elif not target_evidence(d):reason='TARGET_VOLUME_YEAR_NOT_QUALIFIED'
            elif identity in seen:reason='DUPLICATE_IDENTIFIER'
            else:
                seen.add(identity)
                if len(selected)<3:selected.append(identity);reason='SELECTED'
                else:reason='AFTER_FIRST_THREE'
            ledger.append(dict(query=query,index=row['index'],identifier=identity,reason=reason,raw=d))
    return dict(selected=selected,ledger=ledger,legacy_catalogue_first3_diagnostic_unused=True)
