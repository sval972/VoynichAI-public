from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from PIL import Image
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E543_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E543/v1');o.mkdir(parents=True,exist_ok=False);rows=[]
for view in p['views']:
    with Image.open(view['source']) as im:
        assert list(im.size)==view['source_dimensions'] and im.mode=='RGB';crop=im.crop(tuple(view['frozen_context_box']));crop.save(view['image_path']);rows.append(dict(identity=view['identity'],source=view['source'],source_sha256=sha(view['source']),box=view['frozen_context_box'],size=list(crop.size),image_path=view['image_path'],image_sha256=sha(view['image_path']),decoded_RGB_bytes_sha256=__import__('hashlib').sha256(crop.tobytes()).hexdigest(),views_not_yet_performed=True))
dump(o/'prepared_contexts.json',rows)
