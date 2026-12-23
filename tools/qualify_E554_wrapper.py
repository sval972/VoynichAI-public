from pathlib import Path
import sys,subprocess,hashlib
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from PIL import Image
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.imaging.fixed_mark_connection import compute
verify_bindings(load('data/metadata/E554_code_stage_binding.json')['bindings']);out=Path('results/E554/qualification');out.mkdir(parents=True,exist_ok=False);q=subprocess.run([sys.executable,'-m','unittest','tests.test_fixed_mark_connection'],capture_output=True,text=True);(out/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 6 tests' in q.stderr;old=load('results/E552/v1/native_paths.json');checks=[]
for row in old['rows']:
    with Image.open(row['source']['path']) as image:image.load();cost,result=compute(np.asarray(image))
    assert all(result[k]==row[k] for k in ['seeds','paths','deltas_gray']) and hashlib.sha256(cost.astype('<u2').tobytes()).hexdigest()==row['luma_decoded_uint16_SHA256'];checks.append(dict(annotation_id=row['annotation_id'],all_seeds_paths_deltas_and_luma_identical=True))
dump(out/'wrapper_parity.json',checks);dump(out/'summary.json',dict(status='pass',sourcefree_fixtures=6,exact_previously_exposed_E552_cases=3,new_additional_target_pixels_or_views=False,no_parameter_changes=True))
