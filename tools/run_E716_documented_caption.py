from pathlib import Path
from datetime import datetime,timezone
from hashlib import sha256
import sys,time,urllib.request,urllib.error,PIL
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.http_entity_retention import retain_http_entity

def main():
    p=load('data/metadata/E716_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E716_code_freeze.json')['bindings'])
    raw=Path('data/raw/external_images/E716');out=Path('results/E716/v1');assert not raw.exists() and not out.exists();raw.mkdir(parents=True);out.mkdir(parents=True)
    target=raw/'response_body.bin';start=time.perf_counter();r=dict(utc=datetime.now(timezone.utc).isoformat(),requested_url=p['url'],get_attempts=1,errors=[],stream=None,visual_views=0,pillow_version=PIL.__version__)
    request=urllib.request.Request(p['url'],headers={'Accept':'image/jpeg','Accept-Encoding':'identity','User-Agent':'VoynichAI/0.1 (local documented-caption source control)'})
    try:
        try:response=urllib.request.urlopen(request,timeout=p['timeout_seconds'])
        except urllib.error.HTTPError as error:response=error
    except Exception as error:r['errors'].append(type(error).__name__+': '+str(error));target.write_bytes(b'')
    else:
        with response:
            r.update(status=response.status,headers=dict(response.headers),final_url=response.geturl(),content_type=response.headers.get_content_type())
            length=response.headers.get('Content-Length')
            if length and not length.isdigit():r['errors'].append('Invalid declared length')
            r['stream']=retain_http_entity(response,target,byte_cap=p['body_cap'],expected_length=int(length) if length and length.isdigit() else None,chunk_size=p['chunk_size'])
            if not r['stream']['complete']:r['errors'].append('Incomplete transfer')
            if response.status!=200:r['errors'].append('HTTP'+str(response.status))
            if r['content_type']!='image/jpeg':r['errors'].append('Not JPEG media')
            if response.headers.get('Content-Encoding') not in (None,'identity'):r['errors'].append('Unexpected content encoding')
    r.update(bytes=target.stat().st_size,sha256=sha(target),raw_path=target.as_posix())
    if not r['errors']:
        try:
            with Image.open(target) as im:
                assert list(im.size)==p['expected_dimensions'] and im.format=='JPEG'
                im.load();r.update(decoded_dimensions=list(im.size),mode=im.mode,format=im.format,decoded_pixel_sha256=sha256(im.tobytes()).hexdigest())
        except Exception as error:r['errors'].append(type(error).__name__+': '+str(error))
    r['image_admitted']=not r['errors']
    if r['image_admitted']:
        verified=out/'source_verified.jpg';verified.write_bytes(target.read_bytes());assert sha(verified)==r['sha256'];r['verified_image_path']=verified.as_posix()
    r['seconds']=time.perf_counter()-start;dump(raw/'receipt.json',r);dump(out/'acquisition_receipt.json',r)
    print('Image admitted',r['image_admitted'],'bytes',r['bytes'],'errors',r['errors'])

if __name__=='__main__':main()
