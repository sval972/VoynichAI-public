"""Retry unchanged fixed source after denied sandbox socket; retain failed v1."""
from pathlib import Path
from datetime import datetime,timezone
import sys,urllib.request
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
g=load('logs/storage_resume_2026_10_03/LR026_primary_source_acquisition_v1_guard.json')
assert g['worker_returncode']==1 and not g['storage_events'] and not g['stop_reason']
log=Path('logs/storage_resume_2026_10_03/LR026_primary_source_acquisition_v1.log').read_text(encoding='utf-8')
assert 'WinError 10013' in log
R=Path('data/raw/LR026_sources');assert R.exists() and not tuple(R.iterdir())
url='https://arxiv.org/pdf/2210.01948v2';target=R/'Ramdas_etal_SAVI_arxiv2210.01948v2.pdf'
with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'VoynichAI local research'}),timeout=60) as response:
    body=response.read();final=response.url;headers=dict(response.headers)
assert body.startswith(b'%PDF-') and len(body)<20*2**20
target.write_bytes(body)
dump(Path('data/metadata/LR026_source_receipt_v2.json'),dict(acquired_utc=datetime.now(timezone.utc).isoformat(),requested_url=url,final_url=final,path=target.as_posix(),sha256=sha(target),bytes=len(body),headers=headers,scope='Universal inference equation16 and e-process domination/threshold validity only; no native manuscript or semantic claim',secondary_primary_reference='https://arxiv.org/abs/1912.11436',secondary_pdf_not_downloaded=True,raw_preserved=True,original_network_permission_failure_preserved=True,original_guard_sha256=sha('logs/storage_resume_2026_10_03/LR026_primary_source_acquisition_v1_guard.json')))
print(dict(path=target.as_posix(),bytes=len(body),sha256=sha(target)))
