from pathlib import Path
from datetime import datetime,timezone
import sys,unittest,time,urllib.request,urllib.error,hashlib
from PIL import Image
import PIL
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.imaging.fixed_quadrants import quadrant_boxes

def main():
    start=time.perf_counter();p=load('data/metadata/E714_preregistration.json')
    verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E714_code_freeze.json')['bindings'])
    suite=unittest.defaultTestLoader.discover('tests',pattern='test_fixed_quadrants.py')
    tests=unittest.TextTestRunner(verbosity=1).run(suite);assert tests.wasSuccessful()
    raw=Path('data/raw/external_images/E714');out=Path('results/E714/v1')
    assert not raw.exists() and not out.exists();raw.mkdir(parents=True);out.mkdir(parents=True)
    receipts=[];success=True
    for index,(url,name,expected) in enumerate(zip(p['urls'],['overview','full'],p['expected_dimensions'])):
        r=dict(index=index,requested_url=url,utc=datetime.now(timezone.utc).isoformat(),expected_dimensions=expected)
        body=b'';failure=None
        try:
            request=urllib.request.Request(url,headers={'Accept':'image/jpeg','User-Agent':'VoynichAI/0.1 (local scholarly image inspection)'})
            try:response=urllib.request.urlopen(request,timeout=p['timeout_seconds'])
            except urllib.error.HTTPError as error:response=error
            with response:
                r.update(status=response.status,headers=dict(response.headers),final_url=response.geturl(),content_type=response.headers.get_content_type())
                body=response.read(p['per_image_byte_cap']+1)
                if len(body)>p['per_image_byte_cap']:body=body[:p['per_image_byte_cap']];failure='Body cap exceeded, prefix retained'
                if response.status!=200:failure=f'HTTP{response.status}, no retry'
                elif r['content_type']!='image/jpeg':failure='Unexpected response media type, no execution/retry'
        except Exception as error:failure=type(error).__name__+': '+str(error)
        dest=raw/(name+'.jpg' if not failure else name+'_failed_body.bin');dest.write_bytes(body)
        r.update(path=dest.as_posix(),bytes=len(body),sha256=sha(dest),failure=failure)
        if not failure:
            try:
                with Image.open(dest) as im:
                    im.load();r.update(decoded_dimensions=list(im.size),mode=im.mode,format=im.format,
                        decoded_pixel_sha256=hashlib.sha256(im.tobytes()).hexdigest())
                    assert list(im.size)==expected and im.format=='JPEG'
            except Exception as error:r['failure']=type(error).__name__+': '+str(error)
        dump(raw/(name+'_receipt.json'),r);receipts.append(r)
        if r['failure']:success=False;break
        assert time.perf_counter()-start < p['phase_seconds']
    derivatives=[]
    if success:
        folder=out/'fixed_views';folder.mkdir()
        with Image.open(raw/'full.jpg') as full:
            full.load()
            for name,box in quadrant_boxes(*full.size):
                crop=full.crop(box);path=folder/(name+'.png');crop.save(path)
                derivatives.append(dict(name=name,path=path.as_posix(),source='data/raw/external_images/E714/full.jpg',
                    box=list(box),dimensions=list(crop.size),mode=crop.mode,sha256=sha(path),
                    decoded_pixel_sha256=hashlib.sha256(crop.tobytes()).hexdigest(),resampled=False))
        assert sum(z.stat().st_size for z in out.rglob('*') if z.is_file())<p['derivative_byte_cap']
    dump(out/'acquisition_and_views.json',dict(source_folio=p['folio'],canvas_id=p['canvas_id'],receipts=receipts,derivatives=derivatives,
        success=success,views_opened=0,view_cap=p['view_cap'],fixtures=tests.testsRun,pillow_version=PIL.__version__,seconds=time.perf_counter()-start))
    print('Acquisition success',success,'requests',len(receipts),'derivatives',len(derivatives))

if __name__=='__main__':main()
