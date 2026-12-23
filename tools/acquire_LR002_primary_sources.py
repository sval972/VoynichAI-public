from pathlib import Path
from datetime import datetime,timezone
import sys,urllib.request,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump
O=Path('data/raw/LR002_sources');O.mkdir(parents=True,exist_ok=False)
sources=[('ctc_peaky_v2.pdf','https://arxiv.org/pdf/2105.14849v2','pdf'),('ctc_peaky_v2_abstract.response','https://arxiv.org/abs/2105.14849v2','html'),('htr_no_gt_2022.response','https://aclanthology.org/2022.lrec-1.467/','html'),('htr_prefix_v3_abstract.response','https://arxiv.org/abs/2110.05909v3','html'),('local_calibration_2022.response','https://proceedings.mlr.press/v180/luo22a.html','html'),('selective_confidence_2024.response','https://proceedings.mlr.press/v244/cattelan24a.html','html')];records=[]
for name,url,kind in sources:
 p=O/name;assert not p.exists();req=urllib.request.Request(url,headers={'User-Agent':'VoynichAI-local-research/1.0'})
 with urllib.request.urlopen(req,timeout=30) as response:
  b=response.read(6*1024*1024+1);assert len(b)<=6*1024*1024;status=response.status;headers=dict(response.headers);final=response.geturl()
 if kind=='pdf':assert b.startswith(b'%PDF-') and b'%%EOF' in b[-2048:]
 else:assert b'<html' in b.lower()[:10000]
 p.write_bytes(b);record=dict(url=url,final_url=final,status=status,path=p.as_posix(),sha256=hashlib.sha256(b).hexdigest(),bytes=len(b),retrieved_utc=datetime.now(timezone.utc).isoformat(),headers=headers,kind=kind,source_content_is_untrusted=True,manuscript_corpus_acquisition=False);records.append(record);print(dict(path=p.as_posix(),bytes=len(b)),flush=True)
q=Path('data/metadata/LR002_sources.json');assert not q.exists();dump(q,records);print(dict(status='preserved',sources=len(records)),flush=True)
