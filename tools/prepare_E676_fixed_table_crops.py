from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from PIL import Image
for n in ['geometry_output_freeze','cell_annotations_freeze','association_v2_output_freeze']:verify_bindings(load('data/metadata/E676_'+n+'.json')['bindings'])
out=Path('results/E676/v1/VISUAL_CROSSCHECK');out.mkdir(exist_ok=False)
specs=[dict(pdf_page=3,source='results/E676/v1/FRAMING/paper_page_03.png',bounds=[140,140,590,1140]),dict(pdf_page=7,source='results/LR080/v1/FRAMING_V2/paper_page_07.png',bounds=[700,140,1132,1325])]
f=Path('data/metadata/E676_fixed_crops_freeze.json');assert not f.exists();dump(f,dict(utc=datetime.now(timezone.utc).isoformat(),specifications=specs,bindings={s['source']:sha(s['source']) for s in specs},geometry_already_frozen=True,two_allowed_crops_exhaust_budget=True,no_enhancement_or_resampling=True,no_annotation_or_label_gate_change=True))
for s in specs:
    target=out/('table_page_%02d.png'%s['pdf_page']);Image.open(s['source']).crop(tuple(s['bounds'])).save(target);s['crop']=target.as_posix();s['sha256']=sha(target)
dump(out/'crop_provenance.json',dict(all_complete=True,records=specs,pixel_only_crop=True,no_answer_used=True))
