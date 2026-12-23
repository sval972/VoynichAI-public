from pathlib import Path
from datetime import datetime,timezone
from urllib.parse import urlsplit
import json,hashlib
root=Path(__file__).resolve().parents[1];p='results/E764/v1/admission/r00_entity.json';r=json.loads((root/p).read_text())
loc=[(i,v) for i,(k,v) in enumerate(r['headers']) if k.casefold()=='location'];assert r['status']==303 and len(loc)==1
i,url=loc[0];u=urlsplit(url);assert u.hostname=='openlibrary.org' and u.path=='/verify_human'
q=dict(utc=datetime.now(timezone.utc).isoformat(),source=p,source_sha256=hashlib.sha256((root/p).read_bytes()).hexdigest(),status=303,
 header_index=i,literal_Location=url,classification='HUMAN_VERIFICATION_ROUTE_NOT_FOLLOWED',source_body_parsed=False,new_requests=0,
 evidence='Only r00 attempted; final audit confirms no PDF choice or subsequent request')
with (root/'results/E764/v1/challenge_route_observation.json').open('x',encoding='utf-8') as f:json.dump(q,f,indent=2);f.write('\n')
print(json.dumps(dict(classification=q['classification'],new_requests=0)))
