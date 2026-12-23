"""Acquire a bounded historical extension at the already-pinned upstream commit."""
import hashlib,json
from datetime import datetime,timezone
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request,urlopen
ROOT=Path(__file__).resolve().parents[1]
base=ROOT/'data/raw/comparisons/lindemann_bowern'
meta=json.loads((ROOT/'data/metadata/comparison_source_manifest.json').read_text('utf-8'))
tree=json.loads((base/'repository_tree.json').read_text('utf-8'))
entries={r['path']:r for r in tree['tree'] if r['type']=='blob'}
names=['Codex_Wormianus_fac','Codex_Wormianus_dip','Necrologium_fac','Necrologium_dip']
paths=['Corpora/Historical_texts/'+n for n in names]+['R code/Historical_texts/cleaned/'+n for n in names]+['R code/Historical_texts/original/Necrologium_'+v+'.txt' for v in ['fac','dip']]
records=[]
for path in paths:
    url='https://raw.githubusercontent.com/chirila/Voynich-public/'+meta['commit_sha']+'/'+quote(path,safe='/')
    target=base/'extension'/path
    if target.exists():data=target.read_bytes()
    else:
        with urlopen(Request(url,headers={'User-Agent':'VoynichAI-research/0.1'}),timeout=45) as r:data=r.read(1_000_001)
    assert len(data)<=1_000_000
    blob=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
    assert blob==entries[path]['sha'],path
    if not target.exists():target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data)
    records.append({'repository_path':path,'local_path':target.relative_to(ROOT).as_posix(),'url':url,'bytes':len(data),'git_blob_sha1':blob,'sha256':hashlib.sha256(data).hexdigest()})
result={'commit_sha':meta['commit_sha'],'retrieved_at':datetime.now(timezone.utc).isoformat(),'files':records,'scope':'Four historical control exports, four alternate export copies, two pre-cleaning Necrologium files. No Voynich corpus fetched.','rights':'Local research cache; upstream asset redistribution rights unresolved; no license inferred.'}
out=ROOT/'data/metadata/historical_extension_manifest.json'
if out.exists():assert json.loads(out.read_text('utf-8'))['files']==records
else:out.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'files':len(records),'bytes':sum(r['bytes'] for r in records)}))
