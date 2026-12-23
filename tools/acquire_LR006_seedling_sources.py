from pathlib import Path
from datetime import datetime,timezone
import sys,json,urllib.request,urllib.error
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('data/raw/LR006_seedling');assert not O.exists();O.mkdir(parents=True);records=[]
def get(url,name):
 p=O/name;assert not p.exists();started=datetime.now(timezone.utc).isoformat();status=None;body=b'';headers={};error=None;final=url
 try:
  with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'VoynichAI documentary source tracing','Accept':'application/vnd.github+json' if 'api.github.com' in url else '*/*'}),timeout=30) as response:status=response.status;final=response.url;headers={k.lower():v for k,v in response.headers.items() if k.lower() in ('date','content-type','etag','last-modified','x-ratelimit-remaining')};body=response.read(12000001);assert len(body)<=12000000
 except urllib.error.HTTPError as exc:status=exc.code;body=exc.read(12000000);error=str(exc)
 except Exception as exc:error=type(exc).__name__+': '+str(exc)
 p.write_bytes(body);records.append(dict(url=url,final_url=final,started_utc=started,status=status,headers=headers,error=error,path=p.as_posix(),bytes=len(body),sha256=sha(p)));dump(Path('data/metadata/LR006_source_HTTP_manifest.json'),dict(scope_sha256=sha('literature/notes/LR006_seedling_scope.md'),responses=records,corpus_data_blob_acquisition=False,externalcode_execution=False,script_sha256=sha(__file__)))
 if status!=200:return None
 if name.endswith('.json'):return json.loads(body)
 return body
get('https://aclanthology.org/W14-2211/','ACL_record.html');get('https://aclanthology.org/W14-2211.pdf','SeedLing_W14-2211.pdf');repo=get('https://api.github.com/repos/alvations/SeedLing','repository.json');commits=get('https://api.github.com/repos/alvations/SeedLing/commits?per_page=100','commits.json');historical=get('https://api.github.com/repos/alvations/SeedLing/commits?until=2016-02-10T22:35:54Z&per_page=1','pre2016_commit.json')
if isinstance(commits,list) and commits:
 head=commits[0]['sha'];tree=get('https://api.github.com/repos/alvations/SeedLing/git/trees/'+commits[0]['commit']['tree']['sha']+'?recursive=1','head_tree.json');get('https://raw.githubusercontent.com/alvations/SeedLing/'+head+'/README.md','README.md')
 if isinstance(tree,dict) and any(z['path']=='seedling/udhr.py' for z in tree.get('tree',[])):get('https://raw.githubusercontent.com/alvations/SeedLing/'+head+'/seedling/udhr.py','udhr_interface.py')
if isinstance(historical,list) and historical:
 h=historical[0];get('https://api.github.com/repos/alvations/SeedLing/git/trees/'+h['commit']['tree']['sha']+'?recursive=1','pre2016_tree.json')
print(dict(responses=len(records),statuses=[z['status'] for z in records],head=commits[0]['sha'] if isinstance(commits,list) and commits else None,before2016=bool(historical),corpus_text_acquired=False))
