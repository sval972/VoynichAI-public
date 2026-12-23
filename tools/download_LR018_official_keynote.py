from pathlib import Path
from datetime import datetime,timezone
import urllib.request,sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
r=load('data/metadata/LR018_preregistration.json');assert sha(r['scope'])==r['scope_sha256'];D=Path('literature/raw/LR018');D.mkdir(exist_ok=True);p=D/'Davis_2022_keynote2_original.pdf';assert not p.exists();url='https://ceur-ws.org/Vol-3313/keynote2.pdf';log=dict(url=url,retrieved_utc=datetime.now(timezone.utc).isoformat(),official_volume='https://ceur-ws.org/Vol-3313/',direct_request_attempt=1,max_bytes=20*1024*1024,no_access_control_bypass=True)
try:
    with urllib.request.urlopen(url,timeout=60) as response:
        log.update(status=response.status,resolved_url=response.geturl(),headers=dict(response.headers));raw=response.read(20*1024*1024+1);assert len(raw)<=20*1024*1024 and raw.startswith(b'%PDF-') and 'pdf' in response.headers.get('Content-Type','').lower();p.write_bytes(raw);log.update(path=p.as_posix(),bytes=len(raw),sha256=sha(p),PDF_header_verified=True)
except Exception as e:
    log.update(error_type=type(e).__name__,error=str(e));dump(D/'official_download_attempt1.json',log);raise
dump(D/'official_download_attempt1.json',log);print({k:v for k,v in log.items() if k not in ('headers',)})
