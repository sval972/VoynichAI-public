from pathlib import Path
from datetime import datetime,timezone
import urllib.request,urllib.error,json,hashlib,sys
ROOT=Path.cwd();sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import dump,sha
O=Path('data/raw/LR005_source_availability');assert not O.exists();O.mkdir(parents=True);records=[];requests=0

def get(url,name):
 global requests
 requests+=1;assert requests<=25;p=O/name;assert not p.exists();started=datetime.now(timezone.utc).isoformat();status=None;body=b'';final=url;headers={};error=None
 try:
  req=urllib.request.Request(url,headers={'User-Agent':'VoynichAI documentary source availability','Accept':'application/vnd.github+json' if 'api.github.com/' in url else '*/*'})
  with urllib.request.urlopen(req,timeout=30) as response:status=response.status;final=response.url;headers={k.lower():v for k,v in response.headers.items() if k.lower() in ('date','content-type','etag','last-modified','x-ratelimit-remaining')};body=response.read(4000001);assert len(body)<=4000000
 except urllib.error.HTTPError as exc:status=exc.code;body=exc.read(4000000);error=str(exc)
 except Exception as exc:error=type(exc).__name__+': '+str(exc)
 p.write_bytes(body);records.append(dict(url=url,final_url=final,started_utc=started,status=status,headers=headers,error=error,path=p.as_posix(),bytes=len(body),sha256=sha(p)));dump(Path('data/metadata/LR005_HTTP_response_manifest.json'),dict(scope_sha256=sha('literature/notes/LR005_source_availability_scope.md'),responses=records,no_corpus_text_files_acquired=True,script_sha256=sha(__file__)))
 if status!=200:return None
 try:return json.loads(body)
 except (json.JSONDecodeError,UnicodeDecodeError):return body.decode('utf-8',errors='replace')

hk=get('https://api.github.com/repos/bmhauer/hk-langid','HK_repository.json');commits=get('https://api.github.com/repos/bmhauer/hk-langid/commits?per_page=100','HK_commits.json');head=None
if isinstance(commits,list):
 assert len(commits)<=12
 for i,c in enumerate(commits):
  if i==0:head=c['sha']
  get('https://api.github.com/repos/bmhauer/hk-langid/git/trees/'+c['sha']+'?recursive=1',f'HK_tree_{i:02d}_{c["sha"]}.json')
 if head:get('https://raw.githubusercontent.com/bmhauer/hk-langid/'+head+'/README','HK_README.txt')
get('https://www.unicode.org/udhr/','Unicode_UDHR_notice.html')
for slug,prefix in [('eric-muller/udhr','EM'),('behnam/unicode-udhr','BU')]:
 repo=get('https://api.github.com/repos/'+slug,prefix+'_repository.json')
 if not isinstance(repo,dict) or 'default_branch' not in repo:continue
 branch=repo['default_branch'];commit=get('https://api.github.com/repos/'+slug+'/commits/'+branch,prefix+'_head_commit.json')
 if not isinstance(commit,dict) or 'sha' not in commit:continue
 version=commit['sha'];tree=get('https://api.github.com/repos/'+slug+'/git/trees/'+version+'?recursive=1',prefix+'_tree.json');get('https://raw.githubusercontent.com/'+slug+'/'+version+'/README.md',prefix+'_README.md')
print(dict(requests=requests,responses=len(records),statuses=[z['status'] for z in records],author_head=head,no_corpus_text_files=True))
