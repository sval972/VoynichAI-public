from pathlib import Path
from collections import Counter
import sys,subprocess,tempfile,base64,hashlib
sys.path.insert(0,str(Path.cwd()))
from PIL import Image,TiffImagePlugin
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.imaging.raster_metadata_gate_v2 import inspect_tiff_header,select_member
p=load('data/metadata/E539_preregistration_v2.json');verify_bindings(p['bindings']);o=Path('results/E539/v2');o.mkdir(parents=True,exist_ok=False);cache=Path('cache/E539_synthetic_metadata');cache.mkdir(parents=True,exist_ok=True)
q=subprocess.run([sys.executable,'-m','unittest','tests.test_raster_metadata_gate_v2'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 20 tests' in q.stderr
rows=[]
with tempfile.TemporaryDirectory(dir=cache) as tmp:
    path=Path(tmp)/'synthetic.tif'
    for width in range(1,9):
        for height in range(1,7):
            for orientation in [None]+list(range(1,9)):
                for mode in ['L','RGB','1']:
                    im=Image.new(mode,(width,height));kw={}
                    if orientation is not None:tag=TiffImagePlugin.ImageFileDirectory_v2();tag[274]=orientation;kw['tiffinfo']=tag
                    im.save(path,format='TIFF',**kw);raw=path.read_bytes();result=inspect_tiff_header(path,width,height);rows.append(dict(width=width,height=height,orientation=orientation,mode=mode,raw_TIFF_base64=base64.b64encode(raw).decode('ascii'),sha256=hashlib.sha256(raw).hexdigest(),result=result))
assert len(rows)==p['synthetic_cases'];counts=dict(Counter(r['result']['status'] for r in rows));assert counts==p['predicted_status_counts'];dump(o/'complete_synthetic_tiff_cases.json',rows)
routecases=[];source='jp2/admin-upload/f/example.tif'
for prefix in ['', 'images/','digipal_project/','digipal_project/images/','./','./images/','./digipal_project/','./digipal_project/images/','other/']:
    headers=[dict(name=prefix+source,kind='REGULAR',size=152)];routecases.append(dict(headers=headers,iipimage=source,result=select_member(headers,source)))
dump(o/'route_cases.json',routecases);dump(o/'summary.json',dict(status='pass_sourcefree_qualification',fixtures=20,synthetic_cases=len(rows),status_counts=counts,route_cases=len(routecases),native_archive_or_pixel_access=False,not_actual_frame_verification=True))
