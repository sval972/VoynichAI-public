from pathlib import Path
import sys,subprocess,tempfile,base64,hashlib
sys.path.insert(0,str(Path.cwd()))
from PIL import Image,TiffImagePlugin
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.imaging.exact_tiff_crop import crop_tiff,save_verified_png
p=load('data/metadata/E544_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E544/v1');o.mkdir(parents=True,exist_ok=False);q=subprocess.run([sys.executable,'-m','unittest','tests.test_exact_tiff_crop'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 12 tests' in q.stderr;cache=Path('cache/E544_matrix');cache.mkdir(parents=True,exist_ok=True);sources=[];rows=[]
with tempfile.TemporaryDirectory(dir=cache) as temporary:
    folder=Path(temporary);assert folder.resolve().is_relative_to(Path.cwd().resolve());path=folder/'source.tif'
    for w in range(1,5):
        for h in range(1,5):
            for mode in ['L','RGB']:
                for orientation in [None,1]:
                    pixels=[y*w+x if mode=='L' else (x,y,y*w+x) for y in range(h) for x in range(w)];im=Image.new(mode,(w,h));im.putdata(pixels);kw={}
                    if orientation is not None:tag=TiffImagePlugin.ImageFileDirectory_v2();tag[274]=orientation;kw['tiffinfo']=tag
                    im.save(path,format='TIFF',compression='raw',**kw);body=path.read_bytes();index=len(sources);sources.append(dict(index=index,width=w,height=h,mode=mode,orientation=orientation,TIFF_base64=base64.b64encode(body).decode(),SHA256=hashlib.sha256(body).hexdigest()))
                    for x0 in range(w):
                        for x1 in range(x0+1,w+1):
                            for y0 in range(h):
                                for y1 in range(y0+1,h+1):
                                    box=[x0,y0,x1,y1];crop,trace=crop_tiff(path,w,h,box);wanted=[pixels[y*w+x] for y in range(y0,y1) for x in range(x0,x1)];assert crop is not None and list(crop.getdata())==wanted;dest=folder/f'crop_{len(rows):04d}.png';saved=save_verified_png(crop,dest);png=dest.read_bytes();rows.append(dict(source_index=index,box=box,trace=trace,saved=saved,PNG_base64=base64.b64encode(png).decode()))
assert len(sources)==64 and len(rows)==1600;dump(o/'synthetic_TIFF_sources.json',sources);dump(o/'complete_crop_matrix.json',rows);dump(o/'summary.json',dict(status='pass_sourcefree_exact_crop',fixtures=12,source_frames=64,integer_crops=1600,no_native_images_or_manual_views=True,shared_Pillow_PNG_codec=True))
