from pathlib import Path
from datetime import datetime,timezone
import sys,time,json,hashlib,urllib.request
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E419_exact_assets import validate_asset,validate_url
ROOT=Path.cwd().resolve();P=load('data/metadata/E419_preregistration.json');verify_bindings(P['bindings'])
out=Path('results/E419/v1');out.mkdir(parents=True,exist_ok=False);start=time.monotonic();receipts=[];requests=[];total=0
def tick():
    if time.monotonic()-start>P['maximum_seconds']:raise TimeoutError('Cooperative acquisition deadline')
class Redirects(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        tick();validate_url(newurl)
        if len(requests)>=P['total_request_cap']:raise RuntimeError('Request cap')
        requests.append(dict(url=newurl,redirect_code=code,from_url=req.full_url));dump(out/'requests.json',requests)
        return super().redirect_request(req,fp,code,msg,headers,newurl)
opener=urllib.request.build_opener(Redirects())
try:
    for a in P['assets']:
        tick();validate_asset(a);path=(ROOT/a['path']).resolve();assert path.is_relative_to(ROOT)
        partial=path.with_name(path.name+'.partial');assert not path.exists() and not partial.exists();path.parent.mkdir(parents=True,exist_ok=True)
        if len(requests)>=P['total_request_cap']:raise RuntimeError('Request cap')
        requests.append(dict(url=a['url'],redirect_code=None));dump(out/'requests.json',requests)
        h=hashlib.sha256();md=hashlib.md5();n=0
        r=dict(asset=a,status='attempt_started',created_utc=datetime.now(timezone.utc).isoformat(),partial_path=partial.relative_to(ROOT).as_posix());receipts.append(r);dump(out/'receipts.json',receipts)
        with opener.open(urllib.request.Request(a['url'],headers={'User-Agent':'VoynichAI-research-byte-acquisition/1','Accept-Encoding':'identity'}),timeout=P['socket_timeout']) as response:
            r.update(http_status=response.status,final_url=response.url,headers=dict(response.headers.items()));validate_url(response.url);assert response.status==200
            dump(out/'receipts.json',receipts)
            with partial.open('xb') as f:
                while True:
                    tick();chunk=response.read(1024*1024)
                    if not chunk:break
                    n+=len(chunk);total+=len(chunk)
                    if n>a['size'] or total>P['total_cap_bytes']:raise RuntimeError('Byte cap / source size overrun')
                    f.write(chunk);h.update(chunk);md.update(chunk)
        r.update(bytes=n,sha256=h.hexdigest(),md5=md.hexdigest())
        assert n==a['size'] and r[a['digest_kind']]==a['digest'],'Source checksum / size mismatch'
        partial.rename(path);r.update(status='verified_raw_bytes',path=a['path']);dump(out/'receipts.json',receipts)
        print(dict(asset=a['filename'],bytes=n,sha256=h.hexdigest()),flush=True)
    status='pass'
except BaseException as e:
    status='incomplete';dump(out/'failure.json',dict(type=type(e).__name__,message=str(e),partial_files=[str(p.relative_to(ROOT)) for a in P['assets'] if (p:=(ROOT/a['path']).with_name(a['filename']+'.partial')).exists()]));raise
finally:
    dump(out/'receipts.json',receipts);dump(out/'producer_summary.json',dict(status=status,body_seconds=time.monotonic()-start,total_bytes_written=total,http_requests=len(requests),assets_verified=sum(r['status']=='verified_raw_bytes' for r in receipts),no_installation_execution_inference=True,no_native_or_protected_values=True))
