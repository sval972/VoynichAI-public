"""Separate three-by-three fraction composition and fixed-context audit."""
from fractions import Fraction as F
from pathlib import Path
import json,math
from tools.run_positional_inventory import load

def homogeneous(rows):return [[F(v) for v in r] for r in rows]+[[F(0),F(0),F(1)]]
def product(a,b):return [[sum(a[r][k]*b[k][c] for k in range(3)) for c in range(3)] for r in range(3)]
def inverse3(m):
    a,b,tx=m[0];c,d,ty=m[1];det=a*d-b*c
    return [[d/det,-b/det,(b*ty-d*tx)/det],[-c/det,a/det,(c*tx-a*ty)/det],[F(0),F(0),F(1)]]
def readmatrix(path):return homogeneous(json.loads(Path(path).read_text(encoding='utf8'),parse_float=str)['original_source_to_target_affine_matrix'])
def audit_chain(p):
    a=readmatrix('results/E442/v1/original_frame_candidate.json');b=readmatrix('results/E455/v1/original_frame_candidate.json');uv_to_yale=product(a,b);yale_to_uv=product(inverse3(b),inverse3(a));nominal=homogeneous(load('results/E451/v1/nominal_reference_center_to_Yale_center.json')['matrix_fraction']);ref_to_uv=product(yale_to_uv,nominal)
    stored=load(p['nominal_reference_center_map']);assert stored['matrix_fraction']==[[str(v) for v in r] for r in ref_to_uv[:2]];assert p['frame_chain']['UV_to_Yale_center_fraction']==[[str(v) for v in r] for r in uv_to_yale[:2]]
    box=p['frame_chain']['fixed_original_Yale_box'];corners=[]
    for x,y in [(box[0],box[1]),(box[2],box[1]),(box[2],box[3]),(box[0],box[3])]:
        point=[F(x)-F(1,2),F(y)-F(1,2),F(1)];corners.append([sum(yale_to_uv[r][k]*point[k] for k in range(3))+F(1,2) for r in [0,1]])
    expected=[math.floor(min(v[0] for v in corners)),math.floor(min(v[1] for v in corners)),math.ceil(max(v[0] for v in corners)),math.ceil(max(v[1] for v in corners))];assert expected==p['target_context']['box'];margin=max(math.ceil(200*(abs(r[0])+abs(r[1]))) for r in yale_to_uv[:2]);assert margin==p['target_margin_original_pixels'];assert 0<=expected[0]<expected[2]<=2412 and 0<=expected[1]<expected[3]<=2375
    return dict(status='pass_independent_exact_frame_chain',context=expected,target_original_margin=margin,not_physical_reference_frame_acceptance=True)
