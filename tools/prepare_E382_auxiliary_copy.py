from pathlib import Path
import sys,shutil
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
reg=load('data/metadata/E382_preregistration.json');verify_bindings(reg['bindings'])
p=Path(reg['inspection_copy']);assert not p.exists();p.parent.mkdir(parents=True)
shutil.copyfile(reg['source_asset'],p);assert sha(p)==sha(reg['source_asset'])
dump(p.parent/'byte_copy_receipt.json',dict(source=reg['source_asset'],copy=p.as_posix(),source_sha256=sha(reg['source_asset']),copy_sha256=sha(p),byte_identical=True,no_pixel_transformation_or_network=True))
print('E382 byte-identical registered image copy prepared; no view yet')
