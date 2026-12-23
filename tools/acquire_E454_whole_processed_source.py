from pathlib import Path
import sys,time,urllib.request,urllib.error,urllib.parse,json,hashlib
from datetime import datetime,timezone
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E454_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E454/v1');o.mkdir(parents=True,exist_ok=False);raw=Path('data/raw/E454_TRAIN_whole_processed');raw.mkdir(parents=True,exist_ok=False);start=time.monotonic();receipts=[];status='incomplete'
class Redirect(urllib.request.HTTPRedirectHandler):
    def __init__(self,url):self.count=0;self.original=urllib.parse.urlsplit(url)
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        self.count+=1;u=urllib.parse.urlsplit(newurl)
        if self.count>2 or u.scheme!='https' or (u.netloc,u.path,u.query)!=(self.original.netloc,self.original.path,self.original.query):raise ValueError('Redirect outside fixed institutional resource')
        return super().redirect_request(req,fp,code,msg,headers,newurl)
def get(name,url,cap,mimes):
    assert len(receipts)<1;target=raw/name;part=raw/(name+'.partial');assert not target.exists() and not part.exists();r=dict(name=name,url=url,status='incomplete',received_bytes=0,partial_path=part.as_posix(),started_utc=datetime.now(timezone.utc).isoformat());receipts.append(r);dump(o/'receipts.json',receipts);redirect=Redirect(url)
    try:
        req=urllib.request.Request(url,headers={'User-Agent':'VoynichAI fixed institutional TRAIN source acquisition'})
        try:response=urllib.request.build_opener(redirect).open(req,timeout=30)
        except urllib.error.HTTPError as e:response=e
        with response,part.open('xb') as h:
            r['HTTP_status']=response.status;r['headers']=dict(response.headers)
            while True:
                chunk=response.read(4096)
                if not chunk:break
                h.write(chunk);h.flush();r['received_bytes']+=len(chunk)
                if r['received_bytes']>cap or time.monotonic()-start>p['maximum_seconds']:raise ValueError('Transfer cap; bytes preserved')
        assert r['HTTP_status']==200,'HTTP source failure';assert r['headers'].get('Content-Type',r['headers'].get('content-type','')).split(';')[0].lower() in mimes,'Unexpected MIME';part.rename(target);r.update(status='pass',raw_path=target.as_posix(),sha256=sha(target),redirects=redirect.count);dump(o/'receipts.json',receipts);return target
    except BaseException as e:r.update(error=dict(type=type(e).__name__,message=str(e)),redirects=redirect.count,partial_sha256=sha(part) if part.exists() else None);dump(o/'receipts.json',receipts);raise
try:
    image=get('whole_uv_candidate.jpg',p['source_url'],p['maximum_image_bytes'],['image/jpeg','image/png']);from PIL import Image
    with Image.open(image) as im:assert im.width*im.height<=p['maximum_decoded_pixels'];im.load();size=list(im.size);mode=im.mode;fmt=im.format;pixels=hashlib.sha256(im.tobytes()).hexdigest()
    match=size==p['expected_size'];dump(o/'reference_binding.json',dict(source_path=image.as_posix(),sha256=sha(image),decoded_size=size,mode=mode,format=fmt,pixel_bytes_sha256=pixels,T2='PASS_AVAILABLE_EXPECTED_DIMENSIONS' if match else 'FAIL_OR_UNKNOWN',processed_candidate_not_physical_UV_or_glyph_truth=True,manual_views=0));status='pass'
except BaseException as e:dump(o/'failure.json',dict(type=type(e).__name__,message=str(e),requests=len(receipts)));raise
finally:dump(o/'producer_summary.json',dict(status=status,body_seconds=time.monotonic()-start,requests=len(receipts),received_bytes=sum(r['received_bytes'] for r in receipts),manual_views=0,no_other_source_or_API_request_or_annotation_changes=True))
print(dict(status=status,size=size,T2='PASS' if match else 'FAIL_OR_UNKNOWN'))
