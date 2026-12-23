from pathlib import Path
from datetime import datetime,timezone
import sys,time,urllib.request,urllib.error,urllib.parse,subprocess,json,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E440_institutional_selection import select,SERVICE
p=load('data/metadata/E440_preregistration.json');verify_bindings(p['bindings']);assert select(load('data/metadata/yale_canvases.json'),load('data/metadata/folio_split.json'))==p['selection'];o=Path('results/E440/v1');o.mkdir(parents=True,exist_ok=False);raw=Path('data/raw/E440_Yale_TRAIN');raw.mkdir(parents=True,exist_ok=False);start=time.monotonic();receipts=[];status='incomplete'
q=subprocess.run([sys.executable,'-m','unittest','tests.test_E440_institutional_selection'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 6 tests' in q.stderr
class Redirect(urllib.request.HTTPRedirectHandler):
    def __init__(self,url):self.count=0;self.original=urllib.parse.urlsplit(url)
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        self.count+=1;u=urllib.parse.urlsplit(newurl)
        if self.count>2 or u.scheme!='https' or (u.netloc,u.path,u.query)!=(self.original.netloc,self.original.path,self.original.query):raise ValueError('Redirect outside fixed institutional resource')
        return super().redirect_request(req,fp,code,msg,headers,newurl)
def get(name,url,cap,mimes):
    assert len(receipts)<2;target=raw/name;part=raw/(name+'.partial');assert not target.exists() and not part.exists();r=dict(name=name,url=url,status='incomplete',received_bytes=0,partial_path=part.as_posix(),started_utc=datetime.now(timezone.utc).isoformat());receipts.append(r);dump(o/'receipts.json',receipts);redirect=Redirect(url)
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
    info=get('info.json',p['selection']['source_info_url'],p['maximum_metadata_bytes'],['application/json','application/ld+json']);d=json.loads(info.read_bytes());assert d.get('@id')==SERVICE;dimensions=[d.get('width'),d.get('height')];assert all(type(v) is int and v>0 for v in dimensions)
    image=get('foldout.jpg',p['selection']['source_image_url'],p['maximum_image_bytes'],['image/jpeg']);from PIL import Image
    with Image.open(image) as im:
        assert im.width*im.height<=p['maximum_decoded_pixels'];im.load();size=list(im.size);mode=im.mode;fmt=im.format;pixelsha=hashlib.sha256(im.tobytes()).hexdigest()
    match=dimensions==size==p['selection']['expected_size'] and mode=='RGB' and fmt=='JPEG';dump(o/'image_binding.json',dict(source_path=image.as_posix(),source_sha256=sha(image),info_path=info.as_posix(),info_sha256=sha(info),current_info_size=dimensions,decoded_size=size,mode=mode,format=fmt,decoded_native_mode_pixel_bytes_sha256=pixelsha,I2='PASS_DECLARED_SERVICE_AND_DECODED_DIMENSIONS' if match else 'FAIL_OR_UNKNOWN',image_is_current_institutional_service_not_camera_original=True,author_annotation_frame_and_units_not_transferred=True))
    dump(o/'exposure_log.json',dict(utc=datetime.now(timezone.utc).isoformat(),physical_group='f85_f86',role='TRAIN',institutional_image_acquired=1,manual_views=0,native_transcription_or_protected_values_exposed=0,existing_witnesses_tokenization_and_role_ledgers_unchanged=True,no_annotation_or_model_training_or_decoding=True));status='pass'
except BaseException as e:dump(o/'failure.json',dict(type=type(e).__name__,message=str(e),requests=len(receipts)));raise
finally:dump(o/'producer_summary.json',dict(status=status,body_seconds=time.monotonic()-start,requests=len(receipts),received_bytes=sum(r['received_bytes'] for r in receipts),no_other_sources_views_coordinate_transfer_or_external_code_execution=True))
print(dict(status=status,dimensions=size,I2='PASS' if match else 'FAIL_OR_UNKNOWN',bytes=sum(r['received_bytes'] for r in receipts)))
