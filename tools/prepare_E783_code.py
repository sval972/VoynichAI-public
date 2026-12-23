"""Derive an additive scope from immutable E782 wrappers; never edit originals."""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
def put(name,text):
    with (R/'tools'/name).open('x',encoding='utf8') as f:f.write(text)
source=(R/'tools/E782_contract.py').read_text()
header='''import re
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
    year_ok=bool(years and all((type(v) is int and v in [1873,1874]) or (type(v) is str and re.fullmatch(r'\\s*(1873|1874)\\s*',v)) for v in years))
    dates=seq(record.get('date'))
    date_ok=bool(dates and all(type(v) is str and re.match(r'^\\s*(1873|1874)(?:\\b|[-/])',v) for v in dates))
    return volume_ok or year_ok or date_ok
'''
tail=source[source.index('def choose('):].replace('year1874(d)','target_evidence(d)').replace('YEAR_UNKNOWN_OR_CONFLICTING','TARGET_VOLUME_YEAR_NOT_QUALIFIED')
put('E783_contract.py',header+tail)
source=(R/'tools/E782_reference.py').read_text()
head=source[:source.index('def date_qualifies(')].replace('date:1874','volume:8').replace('title:philologie','date:1873')
logic='''def target_evidence(d):
    def entries(k):
        x=d.get(k)
        if x is None:return []
        return x if isinstance(x,list) else [x]
    def volume(x):
        if type(x)==int:return x==8
        return isinstance(x,str) and x.strip().casefold() in ('8','viii')
    def year(x):
        if type(x)==int:return x==1873 or x==1874
        return isinstance(x,str) and re.fullmatch(r'\\s*(1873|1874)\\s*',x) is not None
    def date(x):return isinstance(x,str) and re.match(r'^\\s*(1873|1874)(?:\\b|[-/])',x) is not None
    for field,predicate in [('volume',volume),('year',year),('date',date)]:
        xs=entries(field)
        if len(xs)>0 and all(predicate(x) for x in xs):return True
    return False
'''
tail=source[source.index('def select_records('):].replace('date_qualifies(d)','target_evidence(d)').replace('YEAR_UNKNOWN_OR_CONFLICTING','TARGET_VOLUME_YEAR_NOT_QUALIFIED')
put('E783_reference.py',head+logic+tail)
for name in ['run_E782.py','audit_E782.py','freeze_E782.py']:
    text=(R/'tools'/name).read_text().replace('E782','E783').replace('date_qualifies','target_evidence').replace('date_cases','target_cases').replace("==12","==16").replace("'f4f81ea8b'","'3606ccb6b'")
    put(name.replace('E782','E783'),text)
print('New E783 copies only; prior wrappers and science modules unchanged')
