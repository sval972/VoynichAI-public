from pathlib import Path
from datetime import datetime,timezone
import urllib.request,urllib.error
from tools.run_positional_inventory import dump,sha
def get(url,accept,name):
    out=Path('results/LR065/v1');raw=Path('literature/raw/LR065');raw.mkdir(exist_ok=True);target=raw/(name+'.body');assert not target.exists();body=bytearray();cap=4*1024**2;r=dict(url=url,request_headers={'Accept':accept},started_utc=datetime.now(timezone.utc).isoformat(),cap_bytes=cap)
    try:
        try:response=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0','Accept':accept}),timeout=30)
        except urllib.error.HTTPError as error:response=error
        with response:
            r.update(http_status=response.status,final_url=response.geturl(),headers=dict(response.headers));complete=False
            while len(body)<cap:
                chunk=response.read(min(65536,cap-len(body)))
                if not chunk:complete=True;break
                body.extend(chunk)
            r['status']='COMPLETE' if complete and response.status==200 else 'HTTP_ERROR' if response.status!=200 else 'CAPPED'
    except Exception as error:r.update(status='REQUEST_ERROR',error_type=type(error).__name__,error=str(error))
    target.write_bytes(body);r.update(body_path=target.as_posix(),bytes=len(body),sha256=sha(target),finished_utc=datetime.now(timezone.utc).isoformat());dump(out/(name+'_receipt.json'),r);return r
