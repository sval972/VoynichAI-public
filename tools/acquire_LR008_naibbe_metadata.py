"""Acquire only two frozen primary metadata endpoints; never follow file links."""
from pathlib import Path
from datetime import datetime,timezone
import sys,json,urllib.request,urllib.error,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
URLS=[('crossref','https://api.crossref.org/works/10.1080/01611194.2025.2566408'),('zenodo','https://zenodo.org/api/records/16415087')]
O=Path('data/raw/LR008_naibbe_metadata/v1');R=Path('results/LR008/v1')
def main():
 r=load('data/metadata/LR008_preregistration.json');assert all(sha(x)==h for x,h in r['code'].items()) and sha(r['protocol'])==r['sha256'];assert not O.exists();O.mkdir(parents=True);responses=[];total=0
 for name,url in URLS:
  tick=time.perf_counter();record=dict(name=name,url=url,created_utc=datetime.now(timezone.utc).isoformat(),role='DOCUMENTARY_METADATA_ONLY');raw=b''
  try:
   req=urllib.request.Request(url,headers={'User-Agent':'VoynichAI-source-metadata/1.0','Accept':'application/json'})
   try:
    with urllib.request.urlopen(req,timeout=30) as z:status=z.status;raw=z.read(1048577);final=z.url;headers=dict(z.headers)
   except urllib.error.HTTPError as e:
    status=e.code;raw=e.read(1048577);final=e.url;headers=dict(e.headers)
   assert len(raw)<=1048576 and total+len(raw)<=5242880;assert final.startswith(('https://api.crossref.org/','https://zenodo.org/'));total+=len(raw);p=O/(name+'.response');p.write_bytes(raw);record.update(status=status,final_url=final,headers=headers,path=p.as_posix(),bytes=len(raw),sha256=sha(p),successful_metadata=False)
   if status==200:
    value=json.loads(raw);assert isinstance(value,dict);record['successful_metadata']=True
  except Exception as e:record.update(exception=type(e).__name__,message=str(e),successful_metadata=False)
  record['seconds']=time.perf_counter()-tick;responses.append(record);dump(Path('data/metadata/LR008_HTTP_manifest.json'),dict(responses=responses,total_bytes=total,scope_sha256=r['sha256'],files_or_corpora_downloaded=False,repository_code_executed=False))
 summary=dict(requested_endpoints=len(URLS),successful_metadata=sum(z['successful_metadata'] for z in responses),failed_endpoints=[z['name'] for z in responses if not z['successful_metadata']],total_bytes=total,metadata_only=True,no_file_links_followed=True);dump(R/'acquisition_summary.json',summary);print(summary,flush=True)
if __name__=='__main__':main()
