"""Bounded first-party Naibbe metadata/code acquisition; never execute source."""
from pathlib import Path
from datetime import datetime,timezone
import sys,urllib.request,json,hashlib,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
O=Path('data/raw/LR007_naibbe');assert not O.exists();O.mkdir(parents=True);manifest=[];total=0;scope='literature/notes/LR007_naibbe_scope.md'
def get(url,label):
 global total
 assert len(manifest)<12;tick=time.perf_counter();req=urllib.request.Request(url,headers={'User-Agent':'VoynichAI-source-audit','Accept':'application/vnd.github+json' if 'api.github.com' in url else '*/*'})
 try:
  with urllib.request.urlopen(req,timeout=30) as r:status=r.status;raw=r.read(1048577);headers=dict(r.headers);final=r.url
  assert len(raw)<=1048576 and status==200;total+=len(raw);assert total<=10485760;path=O/(f'{len(manifest):02d}_'+label);path.write_bytes(raw);record=dict(url=url,final_url=final,status=status,created_utc=datetime.now(timezone.utc).isoformat(),path=path.as_posix(),bytes=len(raw),sha256=sha(path),seconds=time.perf_counter()-tick,role='DOCUMENTARY_DISCOVERY_STATIC');manifest.append(record);dump(Path('data/metadata/LR007_HTTP_manifest.json'),dict(scope=scope,scope_sha256=sha(scope),responses=manifest,total_bytes=total,repository_code_executed=False,corpus_or_native_data_acquired=False));return raw,record
 except Exception as e:
  manifest.append(dict(url=url,label=label,status='failed',exception=type(e).__name__,message=str(e),created_utc=datetime.now(timezone.utc).isoformat()));dump(Path('data/metadata/LR007_HTTP_manifest.json'),dict(scope=scope,scope_sha256=sha(scope),responses=manifest,total_bytes=total,repository_code_executed=False,corpus_or_native_data_acquired=False));raise
base='https://api.github.com/repos/greshko/naibbe-cipher';repo,_=get(base,'repository.json');repo=json.loads(repo);head,_=get(base+'/commits/'+repo['default_branch'],'head.json');head=json.loads(head);commit=head['sha'];history,_=get(base+'/commits?per_page=30','history.json');history=json.loads(history);tree,_=get(base+'/git/trees/'+head['commit']['tree']['sha']+'?recursive=1','tree.json');tree=json.loads(tree);assert not tree['truncated'] and len(tree['tree'])<=500;byname={z['path']:z for z in tree['tree']};rows=[]
for name in ('README.md','LICENSE','naibbe.py','naibbe_v2.py','naibbe_cv_vc_reuse.py','decrypt_naibbe.py','references/naibbe_tables.csv'):
 entry=byname[name];assert entry['type']=='blob' and entry['size']<=1048576;raw,record=get('https://raw.githubusercontent.com/greshko/naibbe-cipher/'+commit+'/'+name,name.replace('/','__'));git=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest();assert git==entry['sha'] and len(raw)==entry['size'];rows.append(dict(repository_path=name,local_path=record['path'],sha256=record['sha256'],Git_blob_SHA1=git,bytes=len(raw)))
dump(Path('data/metadata/LR007_source_inventory.json'),dict(repository='greshko/naibbe-cipher',default_branch=repo['default_branch'],head=commit,head_date=head['commit']['committer']['date'],tree_SHA1=head['commit']['tree']['sha'],tree_entries=len(tree['tree']),tree_truncated=False,history_commits_returned=len(history),history_oldest_returned=history[-1]['sha'],sources=rows,whitelist_only=True,code_imported_or_executed=False,corpus_or_native_content_acquired=False,scope_sha256=sha(scope)));print(dict(status='source_bytes_acquired_pending_static_audit',head=commit,responses=len(manifest),bytes=total),flush=True)
