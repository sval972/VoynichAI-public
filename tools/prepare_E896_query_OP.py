from pathlib import Path
from urllib.parse import urlencode
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E895_io import write, now
params=[('query.title','Voynich'),('filter','from-pub-date:2024-01-01,until-pub-date:2026-10-20'),('sort','published'),('order','desc'),('rows','20'),('select','DOI,title,author,issued,type,URL,link')]
url='https://api.crossref.org/works?'+urlencode(params)
write('data/metadata/E896_query_seed.json',dict(utc=now(),URL=url,parameters=params,source='publisher-deposited Crossref catalogue metadata',not_comprehensive_or_primary_method_evidence=True,no_network_yet=True))
print(url)
