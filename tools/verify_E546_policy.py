from pathlib import Path
from collections import Counter
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E546_preregistration.json')['bindings']);verify_bindings(load('data/metadata/E546_qualification_output_binding.json')['bindings']);out=Path('results/E546/qualification');rows=load(out/'complete_metadata_cases.json');assert len(rows)==3072;seen=set();accepted=0
for row in rows:
    a,b=row['frames'];signature=(a['width'],a['height'],b['width'],b['height'],b['orientation'],b['subfile_type']);assert signature not in seen;seen.add(signature);w,h=a['width'],a['height'];sw,sh=b['width'],b['height'];shape=sw in {max(1,w//2),max(1,(w+1)//2)} and sh in {max(1,h//2),max(1,(h+1)//2)} and (sw<w or sh<h);wanted=shape and b['orientation'] in [None,1] and b['subfile_type'] in [None,1];assert (row['result']['selected_frame']==0)==wanted
    if wanted:accepted+=1;assert row['result']['physical_folio_frame_glyph_roles_unverified']
assert accepted==96;dump(out/'independent_metadata_policy_audit.json',dict(status='pass',complete_cases=3072,accepted=96,refused=2976,no_production_policy_import=True,no_native_file_or_pixel_access=True))
