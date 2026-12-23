"""Freeze and fetch only E019's hash-ranked immutable Casebooks sample."""
import argparse,hashlib,json,sys,time,urllib.request,urllib.error
from datetime import datetime,timezone
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.run_development_models import load,sha,dump
COMMIT='9d42295d72b5ba8889575a32d79311cc72bce73a';TREE=R/'data/raw/E018_sources/casebooks_cases_tree.json';SEL=R/'data/metadata/E019_selection.json';MAN=R/'data/metadata/E019_source_manifest.json';LOG=R/'logs/E019_acquisition.jsonl';BASE=R/'data/raw/E019_casebooks'
def select():
 tree=load(TREE);assert not tree['truncated'];rows=[x for x in tree['tree'] if x['path'] not in ['CASE1.xml','CASE2.xml']];rows.sort(key=lambda x:(hashlib.sha256(('E019-case-sample-v1|'+x['path']).encode()).digest(),x['path']))
 chosen=[{'rank':i,'name':x['path'],'git_blob_sha1':x['sha'],'bytes':x['size'],'url':f'https://raw.githubusercontent.com/CasebooksProject/casebooks-data/{COMMIT}/cases/'+x['path']} for i,x in enumerate(rows[:256])]
 s={'protocol_sha256':sha('experiments/E019_casebooks_protocol_v1.md'),'tree_sha256':sha(TREE),'commit':COMMIT,'frame':len(tree['tree']),'eligible_frame':len(rows),'selection':chosen}
 if SEL.exists():assert load(SEL)==s
 else:dump(SEL,s)
 return s
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,req,fp,code,msg,headers,newurl):raise ValueError('Unexpected immutable-source redirect: '+newurl)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--select-only',action='store_true');a=ap.parse_args();s=select()
 if a.select_only:print('Frozen 256 IDs; expected bytes',sum(x['bytes'] for x in s['selection']));return
 BASE.mkdir(parents=True,exist_ok=True);m=load(MAN) if MAN.exists() else {'experiment':'E019','selection_sha256':sha(SEL),'files':[]};assert m['selection_sha256']==sha(SEL);ledger=[json.loads(l) for l in LOG.read_text(encoding='utf-8').splitlines()] if LOG.exists() else [];assert len(ledger)<=768;opener=urllib.request.build_opener(NoRedirect())
 for x in s['selection']:
  p=BASE/x['name'];old=next((f for f in m['files'] if f['name']==x['name']),None)
  if old:assert p.exists() and sha(p)==old['sha256'];continue
  if p.exists():raise ValueError('Unmanifested file must be audited, not overwritten: '+x['name'])
  previous=sum(l['name']==x['name'] for l in ledger)
  for attempt in range(previous+1,4):
   assert len(ledger)<768;used=sum(f.get('bytes',0) for f in ledger);assert used+x['bytes']<=20_000_000 and x['bytes']<=1_000_000
   row={'name':x['name'],'url':x['url'],'attempt':attempt,'time':datetime.now(timezone.utc).isoformat()}
   try:
    with opener.open(urllib.request.Request(x['url'],headers={'User-Agent':'VoynichAI bounded source inventory'}),timeout=20) as f:
     row.update({'status':f.status,'resolved_url':f.url,'content_type':f.headers.get('Content-Type')});limit=min(1_000_000,20_000_000-used);assert int(f.headers.get('Content-Length','0'))<=limit;data=f.read(limit+1);row['bytes']=len(data);assert len(data)<=limit
    h=hashlib.sha256(data).hexdigest();git=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
    if git!=x['git_blob_sha1'] or len(data)!=x['bytes']:
     q=BASE/(x['name']+'.unexpected.'+str(attempt));q.write_bytes(data);row.update({'unexpected_path':q.relative_to(R).as_posix(),'sha256':h,'bytes':len(data)});raise ValueError('Pinned Git blob/size mismatch')
    p.write_bytes(data);item={**row,'rank':x['rank'],'local_path':p.relative_to(R).as_posix(),'bytes':len(data),'sha256':h,'git_blob_sha1':git};m['files'].append(item);dump(MAN,m);row.update({'outcome':'saved','sha256':h,'bytes':len(data)})
   except Exception as e:row.update({'outcome':'failed','error':str(e)})
   with LOG.open('a',encoding='utf-8') as f:f.write(json.dumps(row)+'\n')
   ledger.append(row)
   if row['outcome']=='saved':break
   print('Failed',x['name'],attempt,row['error'],flush=True)
  if len(m['files'])%32==0:print('Checkpoint',len(m['files']),'of 256; bytes',sum(f['bytes'] for f in m['files']),flush=True)
 print('Acquisition complete',len(m['files']),'of 256; attempts',len(ledger),flush=True)
if __name__=='__main__':main()
