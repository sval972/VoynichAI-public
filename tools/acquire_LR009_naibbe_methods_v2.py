from pathlib import Path
from datetime import datetime,timezone
import sys,urllib.request,urllib.error,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
r=load('data/metadata/LR009_amendment_v2.json');assert all(sha(x)==h for x,h in r['code'].items()) and sha(r['protocol'])==r['sha256'];old=load('data/metadata/LR009_HTTP_manifest.json');assert len(old['responses'])==2 and all(not z['PDF_acquired'] for z in old['responses']);url=load('data/metadata/LR009_preregistration.json')['requests']['supplement'];O=Path('data/raw/LR009_naibbe_methods/v2');assert not O.exists();O.mkdir();raw=b'';status=None;final=url;headers={};error=None
try:
 try:
  with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'VoynichAI documentary methods review','Accept':'*/*'}),timeout=30) as z:status=z.status;raw=z.read(12000001);final=z.url;headers=dict(z.headers)
 except urllib.error.HTTPError as e:status=e.code;raw=e.read(12000001);final=e.url;headers=dict(e.headers);error=str(e)
 assert len(raw)<=12000000 and len(raw)+old['total_bytes']<=24000000 and final==url
except Exception as e:error=type(e).__name__+': '+str(e)
ok=status==200 and raw.startswith(b'%PDF-');p=O/('supplement.pdf' if ok else 'supplement.failed_response');p.write_bytes(raw);record=dict(url=url,final_url=final,status=status,headers=headers,error=error,path=p.as_posix(),bytes=len(raw),sha256=sha(p),PDF_acquired=ok,created_utc=datetime.now(timezone.utc).isoformat(),role='DOCUMENTARY_PUBLIC_DISCOVERY')
if ok:assert len(raw)==2563905 and hashlib.md5(raw).hexdigest()=='562fecb3b3bd80ee9e3f307d05383f06';record['remote_size_and_MD5_verified']=True
dump(Path('data/metadata/LR009_HTTP_manifest_v2.json'),dict(responses=[record],original_manifest='data/metadata/LR009_HTTP_manifest.json',total_requests=3,total_bytes=len(raw)+old['total_bytes'],scope_sha256=r['sha256'],main_PDF_failure_not_resolved=True));print(dict(status='acquired' if ok else 'failed',bytes=len(raw)))
