from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E686_adapter_v2_freeze.json')['bindings'])
old=Path('tools/prepare_E686_fixed_views.py').read_text(encoding='utf8')
old=old.replace("out=Path('results/E686/v1/VIEWS')","out=Path('results/E686/v1/VIEWS_V2')")
old=old.replace("assert im.mode=='RGB' and im.n_frames==1;im.load()","assert im.mode=='RGB';im.seek(0);im.load()")
old=old.replace("record['utc']=datetime.now", "record['all_frame_metadata']=load('results/E686/v1/all_tiff_frame_metadata.json');record['selected_frame']=0;record['selection_reason']='First full-resolution frame matches source-declared master dimensions; reduced second frame retained raw and not viewed';record['utc']=datetime.now")
assert 'im.n_frames==1' not in old and 'VIEWS_V2' in old
exec(compile(old,'tools/prepare_E686_fixed_views_v2.py::preserved_adapter','exec'))
