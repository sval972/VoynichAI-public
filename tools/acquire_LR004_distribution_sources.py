from pathlib import Path
from datetime import datetime,timezone
import urllib.request,urllib.error,hashlib,json,sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump
O=Path('data/raw/LR004_distribution_sources');assert not O.exists();O.mkdir(parents=True);records=[]
for name,url in [('distribution_general_v3','https://arxiv.org/pdf/0907.1558v3'),('distribution_general_abstract_v3','https://arxiv.org/abs/0907.1558v3'),('voynich_2013_primary_HTML','https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0066344')]:
 try:
  req=urllib.request.Request(url,headers={'User-Agent':'VoynichAI local scholarly research; versioned source preservation'});response=urllib.request.urlopen(req,timeout=45);body=response.read();status=response.status;headers=dict(response.headers);resolved=response.url
 except urllib.error.HTTPError as error:body=error.read();status=error.code;headers=dict(error.headers);resolved=error.url
 path=O/(name+'.response');path.write_bytes(body);records.append(dict(name=name,url=url,resolved_url=resolved,status=status,headers=headers,created_utc=datetime.now(timezone.utc).isoformat(),path=path.as_posix(),sha256=hashlib.sha256(body).hexdigest(),bytes=len(body),native_content_consultation='2013abstract/metadataonly; never read nativewordtables/figures' if name.startswith('voynich') else 'general language preprint v3; full review planned'))
dump(Path('data/metadata/LR004_distribution_sources_v1.json'),dict(records=records,scope='general-language methods review and 2013Voynichabstractonly, no reserved corpus or nativewordtable extraction'));print([{k:r[k] for k in ('name','status','bytes')} for r in records])
