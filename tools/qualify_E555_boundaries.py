from pathlib import Path
from itertools import combinations,product
import sys,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.imaging.exact_annotation_rectangle import classify,pixel_membership
p=load('data/metadata/E555_preregistration.json');verify_bindings(p['bindings']);out=Path('results/E555/qualification');out.mkdir(parents=True,exist_ok=False);q=subprocess.run([sys.executable,'-m','unittest','tests.test_exact_annotation_rectangle'],capture_output=True,text=True);(out/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 10 tests' in q.stderr;patterns=[];memberships=[]
for index,((ax,bx),(ay,by)) in enumerate(product(combinations(range(5),2),repeat=2)):
    corners=[[ax/2,ay/2],[bx/2,ay/2],[bx/2,by/2],[ax/2,by/2]];result=None
    for orientation in [0,1]:
        ordered=corners if orientation==0 else corners[::-1]
        for start in range(4):
            ring=ordered[start:]+ordered[:start];ring=ring+[ring[0]];result=classify(ring,2,2);assert result['status']=='EXACT_SIMPLE_AXIS_ALIGNED_RECTANGLE';patterns.append(dict(rectangle_index=index,orientation=orientation,start=start,result=result))
    half_cells={(x,y) for x in range(ax,bx) for y in range(4-by,4-ay)}
    for x,y in product(range(-1,3),repeat=2):
        pixel_cells={(2*x+dx,2*y+dy) for dx in range(2) for dy in range(2)};count=len(half_cells&pixel_cells);expected='FULL_PIXEL_CONTAINMENT' if count==4 else 'PARTIAL_PIXEL_INTERSECTION' if count else 'OUTSIDE_NO_POSITIVE_AREA_INTERSECTION';actual=pixel_membership(result['continuous_H_minus_y_rectangle'],[x,y]);assert actual==expected;memberships.append(dict(rectangle_index=index,pixel=[x,y],intersecting_half_cells=count,result=actual))
assert len(patterns)==p['rectangle_presentations'] and len(memberships)==p['membership_cases'];dump(out/'complete_rectangle_presentations.json',patterns);dump(out/'complete_pixel_memberships.json',memberships);dump(out/'summary.json',dict(status='pass',fixtures=10,unique_half_grid_rectangles=100,rectangle_presentations=len(patterns),membership_cases=len(memberships),independent_half_cell_set_intersection_oracle=True,no_native_pixels_or_source_geometry_statistics=True))
