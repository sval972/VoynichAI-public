from pathlib import Path
import sys,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E934_io as io
from PIL import Image
import PIL,PIL.Image,PIL._imaging
io.guard('OP_E934_registration_v1');io.local(io.BASE+'/owned').mkdir(parents=True,exist_ok=False)
for name,extra in [('fixture',0),('different',1)]:
 im=Image.new('RGB',(11,7));im.putdata([((17*i+5+extra)%256,(29*i+7)%256,(31*i+11)%256)for i in range(77)]);im.save(io.local(io.BASE+'/owned/'+name+'.png'),format='PNG')
path=io.BASE+'/owned/fixture.png';io.write('data/metadata/E934_owned_fixture.json',dict(path=path,bytes=io.local(path).stat().st_size,SHA256=io.sha(path),dimensions=[11,7]))
io.write('data/metadata/E934_tool_plan.json',dict(exact_tool='view_image',calls=[dict(path=str(io.local(path)),detail='original')],one_owned_call_only=True,no_image_emission=True))
runtime=[sys.executable,PIL.__file__,PIL.Image.__file__,PIL._imaging.__file__]
io.write('data/metadata/E934_fixture_factory_receipt.json',dict(utc=io.now(),Pillow_version=PIL.__version__,source_free=True,fixture_path=path,source_file_not_manuscript=True,runtime_files=[dict(path=p,sha256=hashlib.sha256(Path(p).read_bytes()).hexdigest())for p in runtime]))
print('E934fixed11x7ownedRGBfixture and onecallplan created; no tool/nativeuse.')
