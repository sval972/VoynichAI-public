from pathlib import Path
from datetime import datetime,timezone
import sys,json,urllib.request,urllib.error,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('data/raw/LR005_source_availability');prior=load('data/metadata/LR005_HTTP_response_manifest.json');records=list(prior['responses']);extra=[]
def get(url,name):
 p=O/name;assert not p.exists();started=datetime.now(timezone.utc).isoformat();status=None;body=b'';headers={};error=None;final=url
 try:
  with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'VoynichAI documentary source availability','Accept':'application/vnd.github+json'}),timeout=30) as response:status=response.status;final=response.url;headers={k.lower():v for k,v in response.headers.items() if k.lower() in ('date','content-type','etag','last-modified','x-ratelimit-remaining')};body=response.read(4000001);assert len(body)<=4000000
 except urllib.error.HTTPError as exc:status=exc.code;body=exc.read(4000000);error=str(exc)
 except Exception as exc:error=type(exc).__name__+': '+str(exc)
 p.write_bytes(body);extra.append(dict(url=url,final_url=final,started_utc=started,status=status,headers=headers,error=error,path=p.as_posix(),bytes=len(body),sha256=sha(p)))
 return json.loads(body) if status==200 else None
for slug,prefix in [('eric-muller/udhr','EM'),('behnam/unicode-udhr','BU')]:
 c=get('https://api.github.com/repos/'+slug+'/commits?until=2016-02-10T22:35:54Z&per_page=1',prefix+'_pre2016_commit.json')
 if isinstance(c,list) and c:get('https://api.github.com/repos/'+slug+'/git/trees/'+c[0]['commit']['tree']['sha']+'?recursive=1',prefix+'_pre2016_tree.json')
commits=load(O/'HK_commits.json');missing=commits[3];tree=missing['commit']['tree']['sha'];empty=hashlib.sha1(b'tree 0\0').hexdigest();dump(Path('data/metadata/LR005_historical_snapshot_response_manifest.json'),dict(scope_sha256=sha('literature/notes/LR005_source_availability_scope.md'),responses=extra,total_requests=len(records)+len(extra),no_corpus_text_files_acquired=True,missing_author_tree_commit=missing['sha'],missing_author_tree_SHA1=tree,canonical_empty_git_tree_SHA1=empty,missing_tree_matches_empty_object=tree==empty,script_sha256=sha(__file__)));print(dict(requests=len(extra),statuses=[z['status'] for z in extra],empty_tree=tree==empty))
