from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from PIL import Image
import numpy as np
p=load('data/metadata/E431_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E431/v1');o.mkdir(parents=True,exist_ok=False)
with Image.open(p['raw_image_path']) as im:
    im.load();assert list(im.size)==p['expected_size'];raw=np.asarray(im).copy();mode=im.mode;im.save(o/'whole_original_row16.png')
with Image.open(o/'whole_original_row16.png') as copy:assert copy.mode==mode and list(copy.size)==p['expected_size'] and np.array_equal(np.asarray(copy),raw)
dump(o/'image_binding.json',dict(raw_path=p['raw_image_path'],raw_sha256=sha(p['raw_image_path']),PNG_path=(o/'whole_original_row16.png').as_posix(),PNG_sha256=sha(o/'whole_original_row16.png'),mode=mode,size=p['expected_size'],lossless_pixels_exact=True,views_before_preparation=0));print('Whole original PNG ready; no view performed')
