"""Pin documentary sources only; do not fetch any new manuscript transcription."""
import hashlib,json,urllib.request
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'data/raw/E008_sources';OUT.mkdir(exist_ok=True)
urls={
 'STA-Eva_def.bit':'https://www.voynich.nu/software/bitrans/STA-Eva_def.bit',
 'bitrans.c':'https://www.voynich.nu/software/bitrans/bitrans.c',
 'Bitrans_manual.pdf':'https://www.voynich.nu/software/bitrans/Bitrans_manual.pdf',
 '000_README.txt':'https://www.voynich.nu/software/000_README.txt',
 'STA1_def.pdf':'https://www.voynich.nu/data/sta/STA1_def.pdf',
 'sta.html':'https://www.voynich.nu/extra/sta.html',
 'sp_transcr.html':'https://www.voynich.nu/extra/sp_transcr.html',
 'units_2608.17096v1.html':'https://arxiv.org/html/2608.17096v1',
 'units_2608.17096v1_abs.html':'https://arxiv.org/abs/2608.17096v1',
}
manifest_path=ROOT/'data/metadata/E008_documentary_sources.json';assert not manifest_path.exists()
items=[]
for name,url in urls.items():
    p=OUT/name;assert not p.exists()
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'VoynichAI research/source-audit'}),timeout=40) as response:
        data=response.read();resolved=response.url;ct=response.headers.get('Content-Type');modified=response.headers.get('Last-Modified')
    p.write_bytes(data)
    items.append({'name':name,'url':url,'resolved_url':resolved,'path':p.relative_to(ROOT).as_posix(),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest(),
      'retrieved_at':datetime.now(timezone.utc).isoformat(),'content_type':ct,'last_modified':modified,'rights':'Local research cache; redistribution not assumed; see rights audit'})
    print(name,len(data),flush=True)
manifest_path.write_text(json.dumps({'scope':'Documentary definitions, code and published research only; no new full transcription', 'files':items},indent=2)+'\n',encoding='utf-8')
