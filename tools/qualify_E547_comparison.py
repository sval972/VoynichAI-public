from pathlib import Path
from io import BytesIO
import sys,subprocess,base64
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from PIL import Image
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.imaging.fixed_frame_comparison import compare
p=load('data/metadata/E547_preregistration.json');verify_bindings(p['bindings']);out=Path('results/E547/qualification');out.mkdir(parents=True,exist_ok=False);q=subprocess.run([sys.executable,'-m','unittest','tests.test_fixed_frame_comparison'],capture_output=True,text=True);(out/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 12 tests' in q.stderr;rows=[]
for path in p['control_images']:
    with Image.open(path) as image:
        image.load();left=np.asarray(image).copy();buffer=BytesIO();image.save(buffer,format='JPEG',quality=90);payload=buffer.getvalue()
    with Image.open(BytesIO(payload)) as image:right=np.asarray(image).copy()
    positive=compare(left,right);negative=compare(left,np.roll(right,8,axis=0));rows.append(dict(source_path=path,JPEG_quality90_base64=base64.b64encode(payload).decode(),positive=positive,shift_negative=negative))
dump(out/'known_source_controls.json',rows);passed=all(row['positive']['limited_spatial_diagnostic'] and not row['shift_negative']['limited_spatial_diagnostic'] for row in rows);dump(out/'summary.json',dict(status='pass_execution_controls_preserved',fixtures=12,known_positive_negative_pairs=4,all_controls_behave_as_predicted=passed,native_P2_interpretation_allowed=passed,new_manual_views=0,native_TIFF_unseen=True))
