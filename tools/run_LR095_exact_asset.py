from pathlib import Path
from datetime import datetime,timezone
import sys,time,urllib.request,urllib.error,hashlib,platform
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.retained_transfer import retain_stream

def main():
    p=load('data/metadata/LR095_preregistration.json');verify_bindings(p['bindings'])
    verify_bindings(load('data/metadata/LR095_code_freeze.json')['bindings'])
    raw=Path('data/raw/external_images/LR095');out=Path('results/LR095/v1')
    assert not raw.exists() and not out.exists();raw.mkdir(parents=True);out.mkdir(parents=True)
    target=raw/'response_body.bin';start=time.perf_counter()
    r=dict(utc=datetime.now(timezone.utc).isoformat(),requested_url=p['url'],get_attempts=1,
           python=platform.python_version(),visual_views=0,stream=None,errors=[])
    request=urllib.request.Request(p['url'],headers={'Accept':'image/jpeg','Accept-Encoding':'identity','User-Agent':'VoynichAI/0.1 (local scholarly source-preservation acquisition)'})
    try:
        try:response=urllib.request.urlopen(request,timeout=p['timeout_seconds'])
        except urllib.error.HTTPError as error:response=error
    except Exception as error:
        r['errors'].append(type(error).__name__+': '+str(error));target.write_bytes(b'')
    else:
        with response:
            r.update(status=response.status,headers=dict(response.headers),final_url=response.geturl(),
                content_type=response.headers.get_content_type(),content_encoding=response.headers.get('Content-Encoding'))
            declared=response.headers.get('Content-Length')
            if declared is not None and not declared.isdigit():r['errors'].append('Invalid declared Content-Length')
            # Write failures propagate: they are not converted to a network error.
            r['stream']=retain_stream(response,target,p['body_cap'],p['chunk_size'],int(declared) if declared and declared.isdigit() else None)
            if not r['stream']['complete']:r['errors'].append('Transfer incomplete: '+r['stream']['termination'])
            if response.status!=200:r['errors'].append('HTTP status not200')
            if r['content_type']!='image/jpeg':r['errors'].append('Media type not JPEG')
            if r['content_encoding'] not in (None,'identity'):r['errors'].append('Unexpected content encoding')
    r.update(bytes=target.stat().st_size,sha256=sha(target),raw_path=target.as_posix())
    if not r['errors']:
        try:
            with Image.open(target) as im:
                im.load();r.update(decoded_dimensions=list(im.size),mode=im.mode,format=im.format,
                    decoded_pixel_sha256=hashlib.sha256(im.tobytes()).hexdigest())
                if list(im.size)!=p['expected_dimensions'] or im.format!='JPEG':r['errors'].append('Decoder dimensions/format mismatch')
        except Exception as error:r['errors'].append(type(error).__name__+': '+str(error))
    r['image_admitted']=not r['errors']
    if r['image_admitted']:
        verified=out/'full_verified.jpg';verified.write_bytes(target.read_bytes());assert sha(verified)==r['sha256']
        r['verified_image_path']=verified.as_posix()
    r['seconds']=time.perf_counter()-start
    dump(raw/'receipt.json',r);dump(out/'run_receipt.json',r)
    print('Image admitted',r['image_admitted'],'bytes',r['bytes'],'errors',r['errors'])

if __name__=='__main__':main()
