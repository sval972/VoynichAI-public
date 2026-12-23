from pathlib import Path
from datetime import datetime,timezone
import sys,urllib.request,urllib.error
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
R=Path('literature/raw/LR027');R.mkdir(exist_ok=True);url='https://repository.upenn.edu/handle/20.500.14332/41254';out=R/'public_handle_response_v1.bin';receipt=R/'download_attempt1.json';assert not out.exists() and not receipt.exists()
record=dict(url=url,started_utc=datetime.now(timezone.utc).isoformat(),ordinary_public_request=True,no_access_control_bypass=True)
try:
 with urllib.request.urlopen(url,timeout=45) as response:
  data=response.read(20*1024*1024+1);assert len(data)<=20*1024*1024;out.write_bytes(data);record.update(status=response.status,final_url=response.geturl(),headers=dict(response.headers),bytes=len(data),path=out.as_posix(),sha256=sha(out),PDF_header_verified=data.startswith(b'%PDF-'))
except (urllib.error.URLError,TimeoutError,OSError) as exc:
 record.update(status='failed',error_type=type(exc).__name__,error=str(exc))
record['finished_utc']=datetime.now(timezone.utc).isoformat();dump(receipt,record);print(record)
