from pathlib import Path
from datetime import datetime,timezone
import sys,json,time,urllib.request,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
o=Path('results/LR049/metadata');o.mkdir(parents=True,exist_ok=False);receipts=[];start=time.monotonic();base='https://api.github.com/repos/alessandroplaca-uro/voynich-spatial-data'
def get(name,url):
    received=b'';status=None;headers=None;error=None;complete=False
    try:
        req=urllib.request.Request(url,headers={'User-Agent':'VoynichAI bounded primary metadata review','Accept':'application/vnd.github+json'})
        with urllib.request.urlopen(req,timeout=30) as response:
            status=response.status;headers=dict(response.headers);received=response.read(1024*1024+1)
            if len(received)>1024*1024:raise ValueError('Metadata byte cap; received prefix preserved')
            complete=True
    except BaseException as e:error=dict(type=type(e).__name__,message=str(e))
    path=o/(name+'.response');path.write_bytes(received);r=dict(name=name,url=url,status=status,headers=headers,bytes=len(received),sha256=sha(path),complete=complete,error=error,received_prefix_preserved=True);receipts.append(r);dump(o/'receipts.json',receipts)
    if not complete:raise RuntimeError('Metadata acquisition incomplete: '+name)
    return json.loads(received)
try:
    ref=get('main_ref',base+'/git/ref/heads/main');commit=ref['object']['sha'];assert ref['object']['type']=='commit' and re.fullmatch('[0-9a-f]{40}',commit)
    tree=get('commit_tree',base+'/git/trees/'+commit+'?recursive=1');assert tree.get('truncated') is False
    entries=tree['tree'];paths=[e['path'] for e in entries];dump(o/'selected_metadata.json',dict(selected_commit=commit,git_tree_sha=tree['sha'],entries=len(entries),documentation_paths=[x for x in paths if x.endswith('.md') or x=='VERSION.json' or x=='LICENSE'],other_paths_metadata_only=True,coordinate_table_bodies_images_code_not_acquired=True,body_seconds=time.monotonic()-start));print(dict(status='pass',commit=commit,entries=len(entries),requests=len(receipts)))
except BaseException as e:dump(o/'failure.json',dict(type=type(e).__name__,message=str(e),requests=len(receipts),elapsed_seconds=time.monotonic()-start));raise
