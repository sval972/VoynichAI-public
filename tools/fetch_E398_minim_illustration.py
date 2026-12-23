from pathlib import Path
from datetime import datetime,timezone
from urllib.request import Request,build_opener,HTTPRedirectHandler
from urllib.error import HTTPError,URLError
from PIL import Image
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
reg=load('data/metadata/E398_preregistration.json');verify_bindings(reg['bindings']);start=time.perf_counter();R=Path('results/E398/v1');assert not R.exists();R.mkdir(parents=True);raw=Path('literature/raw/E398');assert not raw.exists();raw.mkdir();status=None;body=b'';headers={};error=None
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None
try:
    try:r=build_opener(NoRedirect()).open(Request(reg['source_url'],headers={'User-Agent':'VoynichAI personal research source preservation'}),timeout=reg['timeout_seconds'])
    except HTTPError as e:r=e
    with r:status=r.code;headers={k:r.headers[k] for k in ['Content-Type','Content-Length','Date','Last-Modified','Location'] if k in r.headers};body=r.read(reg['body_cap']+1)
except (URLError,TimeoutError,OSError) as e:error=type(e).__name__+': '+str(e)
p=raw/'source_response.bin';p.write_bytes(body);valid=False;imageinfo=None;imagepath=None
if status==200 and error is None and len(body)<=reg['body_cap']:
    try:
        with Image.open(p) as im:
            info=dict(format=im.format,size=list(im.size),mode=im.mode,exif_orientation=im.getexif().get(274),decoded_pixels=im.width*im.height)
            if info['format']=='JPEG' and info['decoded_pixels']<=reg['pixel_cap']:
                im.load();imageinfo=info;valid=True;imagepath=(raw/'Incubator-21-1_advertised_original.jpg').as_posix();Path(imagepath).write_bytes(body)
    except (OSError,ValueError) as e:error=type(e).__name__+': '+str(e)
dump(R/'source_receipt.json',dict(fetched_utc=datetime.now(timezone.utc).isoformat(),url=reg['source_url'],requests=1,redirects_followed=0,status=status,selected_public_headers=headers,raw_response_path=p.as_posix(),raw_sha256=sha(p),body_bytes=len(body),within_body_cap=len(body)<=reg['body_cap'],error=error,valid_jpeg=valid,image_path=imagepath,image_info=imageinfo,views=0,crops=0,seconds=time.perf_counter()-start));print(dict(status=status,bytes=len(body),valid_jpeg=valid,image_path=imagepath,image_info=imageinfo,error=error))
