from pathlib import Path
from urllib.parse import urlencode
import subprocess,sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import write,now,WORKER
query='title:("botanical magazine") AND creator:(Curtis) AND year:1787 AND mediatype:texts'
fields=['identifier','title','creator','year','date','volume','collection','mediatype']
pairs=[('q',query)]+[('fl[]',f) for f in fields]+[('sort[]','identifier asc'),('rows','5'),('page','1'),('output','json')]
url='https://archive.org/advancedsearch.php?'+urlencode(pairs)
write('data/metadata/LR159_query_seed.json',dict(utc=now(),before_registration_or_GET=True,query=query,requested_fields=fields,URL=url,max_queries=1,max_rows=5,first_eligible_identifier_only_not_verified_book_or_images=True))
subprocess.run([WORKER,'-X','utf8','tools/lookup_source_history.py','--url',url,'--output','data/metadata/LR159_history_lookup.json'],cwd=R,check=True)
print(json.dumps(dict(URL=url,external_requests=0)))
