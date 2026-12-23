from pathlib import Path
from datetime import datetime,timezone
import sys,time,hashlib,urllib.request,urllib.error
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E419_exact_assets import validate_asset,validate_url
ROOT=Path.cwd().resolve();P=load('data/metadata/E420_preregistration.json');verify_bindings(P['bindings']);R=Path('results/E420/v1');R.mkdir(parents=True,exist_ok=False)
start=time.monotonic();attempts=[];requests=[];total=0;finals=[]
def tick():
    if time.monotonic()-start>P['maximum_seconds']:raise RuntimeError('Cooperative total deadline')
class Redirects(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        tick();validate_url(newurl)
        if len(requests)>=P['total_request_cap']:raise RuntimeError('Request cap')
        requests.append(dict(url=newurl,from_url=req.full_url,redirect_code=code));dump(R/'requests.json',requests)
        return super().redirect_request(req,fp,code,msg,headers,newurl)
opener=urllib.request.build_opener(Redirects());fatal=None
try:
    for a in P['assets']:
        validate_asset(a);path=(ROOT/a['path']).resolve();assert path.is_relative_to(ROOT) and not path.exists();path.parent.mkdir(parents=True,exist_ok=True)
        for number in range(1,P['attempts_per_asset']+1):
            tick();partial=path.with_name(path.name+'.attempt'+str(number)+'.partial');assert not partial.exists()
            r=dict(asset=a,attempt=number,status='started',partial_path=partial.relative_to(ROOT).as_posix(),started_utc=datetime.now(timezone.utc).isoformat());attempts.append(r);dump(R/'attempts.json',attempts)
            h=hashlib.sha256();md=hashlib.md5();n=0
            try:
                if len(requests)>=P['total_request_cap']:raise RuntimeError('Request cap')
                requests.append(dict(url=a['url'],redirect_code=None,asset=a['filename'],attempt=number));dump(R/'requests.json',requests)
                with opener.open(urllib.request.Request(a['url'],headers={'User-Agent':'VoynichAI personal research source preservation','Accept-Encoding':'identity'}),timeout=P['socket_timeout']) as response:
                    validate_url(response.url);r.update(http_status=response.status,final_url=response.url,headers=dict(response.headers.items()));assert response.status==200;dump(R/'attempts.json',attempts)
                    with partial.open('xb') as f:
                        while True:
                            tick();chunk=response.read(1024*1024)
                            if not chunk:break
                            f.write(chunk);n+=len(chunk);total+=len(chunk);h.update(chunk);md.update(chunk)
                            if n>a['size'] or total>P['total_cap_bytes']:raise RuntimeError('Byte cap/source overrun')
                r.update(bytes=n,sha256=h.hexdigest(),md5=md.hexdigest())
                if n!=a['size'] or r[a['digest_kind']]!=a['digest']:raise RuntimeError('Advertised size/digest mismatch')
                partial.rename(path);r.update(status='verified',path=a['path']);finals.append(a['path']);print(dict(asset=a['filename'],status='verified',bytes=n,sha256=h.hexdigest()),flush=True);break
            except (urllib.error.URLError,TimeoutError,ConnectionError) as e:
                if isinstance(e,urllib.error.HTTPError):raise
                r.update(status='transport_failed',error_type=type(e).__name__,error=str(e),bytes=n,sha256=h.hexdigest(),md5=md.hexdigest());print(dict(asset=a['filename'],attempt=number,status=r['status'],error=r['error']),flush=True)
            finally:
                dump(R/'attempts.json',attempts)
except BaseException as e:
    fatal=dict(type=type(e).__name__,message=str(e));dump(R/'fatal_failure.json',fatal);raise
finally:
    dump(R/'requests.json',requests);dump(R/'producer_summary.json',dict(status='pass' if len(finals)==2 and fatal is None else 'incomplete',body_seconds=time.monotonic()-start,assets_verified=finals,total_bytes_written=total,http_requests=len(requests),attempts=len(attempts),fatal=fatal,no_execution_install_inference=True,no_native_or_protected_values=True))
