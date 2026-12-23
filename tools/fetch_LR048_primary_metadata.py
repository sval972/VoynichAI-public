from pathlib import Path
from datetime import datetime,timezone
import sys,json,urllib.request,urllib.error,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
freeze=load('data/metadata/LR048_text_metadata_freeze_v1.json');verify_bindings(freeze['bindings']);R=Path('literature/raw/LR048_metadata');assert not R.exists();R.mkdir(parents=True);receipts=[]
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None
opener=urllib.request.build_opener(NoRedirect());start=time.perf_counter()
for item in freeze['endpoints']:
    request=urllib.request.Request(item['url'],headers={'User-Agent':'VoynichAI research metadata readiness','Accept':'application/json'});status=None;headers={};error=None
    try:
        with opener.open(request,timeout=20) as response:status=response.status;headers=dict(response.headers);body=response.read(1048577)
    except urllib.error.HTTPError as exc:status=exc.code;headers=dict(exc.headers);body=exc.read(1048577);error=type(exc).__name__
    except (urllib.error.URLError,TimeoutError,OSError) as exc:body=b'';error=repr(exc)
    path=R/(item['name']+'.response');assert not path.exists();path.write_bytes(body);parsed=False
    if status==200 and len(body)<=1048576:
        try:json.loads(body.decode('utf8'));parsed=True
        except (ValueError,UnicodeError):pass
    receipts.append(dict(name=item['name'],url=item['url'],status=status,response_path=path.as_posix(),bytes_retained=len(body),sha256=sha(path),headers=headers,json_parsed=parsed,error=error,no_redirect_or_retry=True));print({k:v for k,v in receipts[-1].items() if k not in ['headers']},flush=True)
dump(R/'receipts.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),ordinary_GET_requests=2,receipts=receipts,source_data_model_or_package_binary_downloads=0,seconds=time.perf_counter()-start))
