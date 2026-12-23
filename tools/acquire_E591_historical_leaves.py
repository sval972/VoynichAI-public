from pathlib import Path
from datetime import datetime,timezone
import sys,urllib.request,urllib.error,hashlib
sys.path.insert(0,str(Path.cwd()))
from PIL import Image
import PIL
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E591_preregistration.json');verify_bindings(p['bindings']);out=Path('results/E591/v1');out.mkdir(parents=True,exist_ok=False);raw=Path('data/images/E591');raw.mkdir(parents=True,exist_ok=False);rows=[]
for source in p['sources']:
    i=source['source_index'];path=raw/f'case_{i}_original.jpg';r=dict(source=source,started_utc=datetime.now(timezone.utc).isoformat(),max_bytes=p['max_bytes_per_image'],admitted=False,manual_views=0,previews=[],Pillow_version=PIL.__version__,Pillow_module_path=PIL.__file__);body=bytearray()
    try:
        try:response=urllib.request.urlopen(urllib.request.Request(source['url'],headers={'User-Agent':'Mozilla/5.0','Accept':'image/jpeg','Accept-Encoding':'identity'}),timeout=30)
        except urllib.error.HTTPError as error:response=error
        with response:
            r.update(http_status=response.status,final_url=response.geturl(),headers=dict(response.headers));complete=False
            while len(body)<p['max_bytes_per_image']:
                chunk=response.read(min(65536,p['max_bytes_per_image']-len(body)))
                if not chunk:complete=True;break
                body.extend(chunk)
            r['status']='COMPLETE' if complete and response.status==200 else 'HTTP_ERROR' if response.status!=200 else 'CAPPED'
        path.write_bytes(body);r.update(raw_path=path.as_posix(),bytes=len(body),sha256=sha(path))
        if r['status']=='COMPLETE':
            with Image.open(path) as image:
                r.update(format=image.format,width=image.width,height=image.height,mode=image.mode,frames=image.n_frames,orientation=image.getexif().get(274));r['admitted']=image.format=='JPEG' and image.size==(source['width'],source['height']) and image.mode=='RGB' and image.n_frames==1 and r['orientation'] in [None,1]
                if r['admitted']:
                    image.load();r['decoded_sha256']=hashlib.sha256(image.tobytes()).hexdigest();w,h=image.size
                    for name,box in [('WHOLE',[0,0,w,h]),('CENTER',[w//5,h//5,4*w//5,4*h//5])]:
                        preview=image.crop(box);preview.thumbnail(tuple(p['preview_box']),Image.Resampling.LANCZOS);target=out/f'case_{i}_{name.lower()}.png';preview.save(target);r['previews'].append(dict(kind=name,rectangle=box,path=target.as_posix(),width=preview.width,height=preview.height,sha256=sha(target),decoded_sha256=hashlib.sha256(preview.tobytes()).hexdigest(),resampling='PIL_LANCZOS'));preview.close()
    except Exception as error:
        r.update(error=dict(type=type(error).__name__,message=str(error)),admitted=False)
        if not path.exists():path.write_bytes(body)
        r.update(raw_path=path.as_posix(),bytes=path.stat().st_size,sha256=sha(path))
    r['finished_utc']=datetime.now(timezone.utc).isoformat();dump(out/f'case_{i}_receipt.json',r);rows.append(r);print(dict(source=i,status=r.get('status'),bytes=r['bytes'],admitted=r['admitted']),flush=True)
dump(out/'summary.json',dict(status='FIXED_HISTORICAL_IMAGE_ACQUISITION_COMPLETE',rows=rows,admitted=sum(r['admitted'] for r in rows),manual_views=0,no_native_pixels=True))
