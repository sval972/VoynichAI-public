from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E550_preregistration.json');verify_bindings(p['bindings']);w,h=p['dimensions'];rows=[]
for meta in p['fixed_rows']:
    box=meta['result']['containing_pixel_box'];x0,y0,x1,y1=box;dx,dy=x1-x0,y1-y0;context=[x0-2*dx,y0-dy,x1+2*dx,y1+dy];ready=0<=context[0]<context[2]<=w and 0<=context[1]<context[3]<=h;rows.append(dict(annotation_id=meta['annotation_id'],core_box=box,expected_context_box=context,context_expected_ready=ready,core_dimensions=[dx,dy]))
sheets=[]
for i in range(3):
    width=height=0
    for r in rows[5*i:5*i+5]:
        dx,dy=r['core_dimensions'];cw,ch=(5*dx,3*dy) if r['context_expected_ready'] else (1,1);width=max(width,20+cw+4*dx+10);height+=max(ch,4*dy)+24
    sheets.append(dict(index=i+1,expected_dimensions=[width,height],pixels=width*height))
target=Path('results/E550/qualification/geometry_plan_preflight.json');assert not target.exists();dump(target,dict(status='pass_metadata_arithmetic_only',rows=rows,sheets=sheets,context_ready=sum(r['context_expected_ready'] for r in rows),native_pixels_accessed=False))
