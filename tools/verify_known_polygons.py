from pathlib import Path
from datetime import datetime,timezone
from fractions import Fraction as F
from xml.dom import minidom
import sys,subprocess
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/E142/v1');r=load('data/metadata/E142_preregistration.json')
assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
x=subprocess.run([sys.executable,'-m','unittest','tests.test_polygon_geometry','tests.test_annotation_geometry','tests.test_alto_markup'],capture_output=True,text=True);assert x.returncode==0 and 'Ran 40 tests' in x.stderr
raw=Path('data/raw/E083_sources/biblia_sample1.xml').read_bytes();assert b'<!DOCTYPE' not in raw;dom=minidom.parseString(raw);nodes=dom.getElementsByTagName('TextLine');records=load(O/'source_polygons.json');old=load('results/E141/v1/geometry.json');im=Image.open('data/raw/E083_sources/biblia_sample1.jpg');coverage=np.zeros((im.height,im.width),dtype=np.uint16);masks={};allflags=[];work=0;pixels=0;pairswork=0

def parse(s):
 parts=s.split()
 if all(',' not in p for p in parts):
  assert len(parts)%2==0;values=[F(p) for p in parts];return list(zip(values[::2],values[1::2])),'whitespace alternating x y'
 assert all(p.count(',')==1 for p in parts);return [tuple(map(F,p.split(','))) for p in parts],'whitespace x,y pairs'

def contains(p,poly):
 x,y=p;n=0
 for a,b in zip(poly,poly[1:]+poly[:1]):
  determinant=(b[0]-a[0])*(y-a[1])-(b[1]-a[1])*(x-a[0])
  if determinant==0 and min(a[0],b[0])<=x<=max(a[0],b[0]) and min(a[1],b[1])<=y<=max(a[1],b[1]):return True
  if (a[1]>y)!=(b[1]>y):
   cross=a[0]+(y-a[1])*(b[0]-a[0])/(b[1]-a[1])
   n+=x<cross
 return bool(n%2)

for i,(node,rec) in enumerate(zip(nodes,records)):
 assert rec['index']==i and rec['line_id']==node.getAttribute('ID')==old['lines'][i]['line_id']
 shapes=[c for c in node.childNodes if c.nodeType==c.ELEMENT_NODE and c.tagName.split(':')[-1]=='Shape'];ps=[c for sh in shapes for c in sh.childNodes if c.nodeType==c.ELEMENT_NODE and c.tagName.split(':')[-1]=='Polygon'];assert len(ps)==1
 source=ps[0].getAttribute('POINTS');poly,syntax=parse(source);bp,bs=parse(node.getAttribute('BASELINE'));assert rec['source_polygon_strings']==[source] and rec['syntax']==syntax and rec['source_baseline_string']==node.getAttribute('BASELINE') and rec['baseline_syntax']==bs
 assert rec['raw_point_fractions']==[[str(x),str(y)] for x,y in poly] and rec['baseline_point_fractions']==[[str(x),str(y)] for x,y in bp]
 # Independent reconstruction of computational duplicate policy.
 clean=[];indices=[];removed=[]
 for k,p in enumerate(poly):
  if clean and p==clean[-1]:removed.append(k)
  else:clean.append(p);indices.append(k)
 while len(clean)>1 and clean[-1]==clean[0]:clean.pop();removed.append(indices.pop())
 assert rec['canonical_point_fractions']==[[str(x),str(y)] for x,y in clean]
 meta=rec['polygon_stats'];area=abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(clean,clean[1:]+clean[:1])))/2;assert area>0 and meta['area_fraction']==str(area) and meta['zero_or_closing_vertex_indices_omitted_for_geometry']==sorted(removed)
 assert meta['raw_vertices']==len(poly) and meta['computational_vertices']==len(clean) and meta['bbox_fraction']==[str(min(p[j] for p in clean)) for j in (0,1)]+[str(max(p[j] for p in clean)) for j in (0,1)]
 x0,y0,x1,y1=rec['source_raster_box'];assert rec['source_raster_box']==old['lines'][i]['clipped_integer_box'];assert rec['geometry_ready'] and rec['polygon_contained'] and all(x0<=a<=x1 and y0<=b<=y1 for a,b in clean)
 flags=[contains(p,clean) for p in bp];allflags.append(flags);assert rec['baseline_vertices_inside']==sum(flags) and rec['baseline_vertices_total']==len(flags) and rec['baseline_all_vertices_inside']==all(flags)
 # Full independent ray-parity raster: no sorted intersections or span rounding.
 expected=np.zeros((y1-y0,x1-x0),dtype=bool);centers=2*np.arange(x0,x1,dtype=np.int64)+1
 for y in range(y0,y1):
  cy=F(2*y+1,2);row=expected[y-y0]
  for a,b in zip(clean,clean[1:]+clean[:1]):
   if (a[1]>cy)!=(b[1]>cy):
    cross=a[0]+(cy-a[1])*(b[0]-a[0])/(b[1]-a[1]);num=cross.numerator;den=cross.denominator
    assert max(abs(int(centers[0])),abs(int(centers[-1])))*den<2**63 and abs(2*num)<2**63
    row^=(centers*den<2*num)
 stored=np.asarray(Image.open(rec['mask_path']));assert set(np.unique(stored))<={0,255};assert stored.shape==expected.shape and np.array_equal(stored>0,expected) and sha(rec['mask_path'])==rec['mask_sha256'] and int(expected.sum())==rec['mask_area_pixels'];masks[i]=expected;coverage[y0:y1,x0:x1]+=expected.astype(np.uint16)
 work+=len(clean)*(y1-y0);pixels+=(x1-x0)*(y1-y0);pairswork+=len(poly)*(len(poly)-1)//2
assert len(nodes)==len(records)==len(masks)==65
pairs=load(O/'candidate_pair_intersections.json');assert [[p['i'],p['j']] for p in pairs]==old['edges']
for p in pairs:
 i,j=p['i'],p['j'];a=records[i]['source_raster_box'];b=records[j]['source_raster_box'];x0=max(a[0],b[0]);y0=max(a[1],b[1]);x1=min(a[2],b[2]);y1=min(a[3],b[3]);n=int((masks[i][y0-a[1]:y1-a[1],x0-a[0]:x1-a[0]]&masks[j][y0-b[1]:y1-b[1],x0-b[0]:x1-b[0]]).sum());assert p['defined'] and n==p['intersection_pixels'] and n>0
assert np.array_equal(np.load(O/'coverage_counts.npz')['coverage'],coverage)
s=load(O/'summary.json');assert s['mask_sum_pixels']==int(coverage.sum())==5243254 and s['union_support_pixels']==int((coverage>0).sum())==5187828 and s['pixels_with_multiple_masks']==int((coverage>1).sum())==55426 and s['maximum_mask_coverage']==int(coverage.max())==2 and s['positive_mask_pairs']==63 and not s['primary_source_support_prediction_pass']
pf=load(O/'preflight.json');assert pf['raw_vector_pair_checks']==pairswork==21107 and pf['raster_work']==dict(edge_checks=work,bbox_pixels=pixels,pair_checks=pairswork) and work==271273 and pixels==8042076 and work<=r['caps']['edge_checks'] and pixels<=r['caps']['bbox_pixels'] and pairswork<=r['caps']['pair_checks']
views=load(O/'view_manifest.json');assert [v['index'] for v in views]==load('results/E141/v1/selection.json')['selected']
for v in views:assert sha(v['path'])==v['sha256'] and list(Image.open(v['path']).size)==v['dimensions'] and v['downscaled_display_only'] and v['display_width_per_arm']<=1000
assert r['frozen_utc']<load(O/'execution.json')['created_utc'];assert all(sum(not b for b in flags)==1 for flags in allflags)
review=load(O/'manual_review.json');assert review['selected']==[v['index'] for v in views] and not review['glyph_truth_certified'] and not review['independent_paleographic_review']
prior=prior_checks();dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fixture_tests=40,source_polygons=65,full_masks_independently_reconstructed=65,raster_pixel_comparisons=pixels,pair_intersections=63,baseline_vertices=sum(map(len,allflags)),baseline_vertices_inside=sum(sum(z) for z in allflags),baseline_lines_with_exactly_one_outside_vertex=65,source_and_preview_links_verified=True,prior_unique_hash_checks=len(prior),primary_scientific_prediction_pass=False));print(load(O/'validation.json'))
