"""Fetch only explicitly selected reference code and non-Voynich controls."""
import hashlib,json
from datetime import datetime,timezone
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request,urlopen
ROOT=Path(__file__).resolve().parents[1]
base=ROOT/'data/raw/comparisons/lindemann_bowern'
meta=json.loads((ROOT/'data/metadata/comparison_source_manifest.json').read_text('utf-8'))
tree=json.loads((base/'repository_tree.json').read_text('utf-8'))
entries={x['path']:x for x in tree['tree'] if x['type']=='blob'}
paths=['README.md','R code/Entropy_Functions.R','R code/3_Create_Historical_Corpus.Rmd','R code/4_Create_Historical_Stat_File.Rmd','Corpora/Historical_texts_statistics.csv','Corpora/Historical_texts/Casebook_diplomatic','Corpora/Historical_texts/Casebook_norm']
licenses=[p for p in entries if any(x in p.lower() for x in ['license','copying'])]
records=[]
for path in paths:
    expected=entries[path]
    url=f"https://raw.githubusercontent.com/chirila/Voynich-public/{meta['commit_sha']}/"+quote(path,safe='/')
    target=base/'selected'/path
    target.parent.mkdir(parents=True,exist_ok=True)
    if target.exists(): data=target.read_bytes()
    else:
        with urlopen(Request(url,headers={'User-Agent':'VoynichAI-research/0.1'}),timeout=45) as response: data=response.read(2_000_001)
        assert len(data)<2_000_000
        target.write_bytes(data)
    git_hash=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
    assert git_hash==expected['sha'],path
    records.append({'repository_path':path,'local_path':target.relative_to(ROOT).as_posix(),'url':url,'bytes':len(data),'git_blob_sha1':git_hash,'sha256':hashlib.sha256(data).hexdigest()})
manifest={'source_id':'LB2020-selected','commit_sha':meta['commit_sha'],'retrieved_at':datetime.now(timezone.utc).isoformat(),'files':records,'license_named_files_in_tree':licenses,'rights':'No license inferred from public accessibility or paper license. Local research cache; do not redistribute source text/code pending rights review.','scope':'Reference code, historical statistics, and two historical Casebook controls only. No additional Voynich transcription downloaded.'}
mp=ROOT/'data/metadata/comparison_selected_manifest.json'
if mp.exists():
    old=json.loads(mp.read_text('utf-8'))
    assert old['files']==records
else: mp.write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'files':len(records),'bytes':sum(r['bytes'] for r in records),'license_files':licenses}))
