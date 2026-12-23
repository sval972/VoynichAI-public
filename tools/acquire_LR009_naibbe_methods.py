from pathlib import Path
import sys,urllib.request,urllib.error,hashlib
from datetime import datetime,timezone
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('data/raw/LR009_naibbe_methods/v1');assert not O.exists();r=load('data/metadata/LR009_preregistration.json');assert sha(r['protocol'])==r['sha256'] and all(sha(x)==h for x,h in r['code'].items());O.mkdir(parents=True);responses=[];total=0
for name,url in r['requests'].items():
 status=None;raw=b'';error=None;final=url;headers={}
 try:
  req=urllib.request.Request(url,headers={'User-Agent':'VoynichAI documentary methods review','Accept':'application/pdf'})
  try:
   with urllib.request.urlopen(req,timeout=30) as z:status=z.status;raw=z.read(12000001);final=z.url;headers=dict(z.headers)
  except urllib.error.HTTPError as e:status=e.code;raw=e.read(12000001);final=e.url;headers=dict(e.headers);error=str(e)
  assert len(raw)<=12000000 and total+len(raw)<=24000000;assert final.startswith(('https://zenodo.org/','https://www.tandfonline.com/','https://tandfonline.com/'));total+=len(raw)
 except Exception as e:error=type(e).__name__+': '+str(e)
 p=O/(name+('.pdf' if status==200 and raw.startswith(b'%PDF-') else '.failed_response'));p.write_bytes(raw);ok=status==200 and raw.startswith(b'%PDF-');record=dict(name=name,url=url,final_url=final,status=status,headers=headers,error=error,path=p.as_posix(),bytes=len(raw),sha256=sha(p),PDF_acquired=ok,created_utc=datetime.now(timezone.utc).isoformat(),role='DOCUMENTARY_PUBLIC_DISCOVERY')
 if name=='supplement' and ok:assert len(raw)==2563905 and hashlib.md5(raw).hexdigest()=='562fecb3b3bd80ee9e3f307d05383f06';record['remote_size_and_MD5_verified']=True
 responses.append(record);dump(Path('data/metadata/LR009_HTTP_manifest.json'),dict(responses=responses,total_bytes=total,scope_sha256=r['sha256'],no_spreadsheet_corpus_or_closedfiles=True))
print(dict(status='acquired_pending_review',PDFs=sum(z['PDF_acquired'] for z in responses),failed=[z['name'] for z in responses if not z['PDF_acquired']],bytes=total))
