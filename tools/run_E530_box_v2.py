from pathlib import Path
from itertools import combinations,product
from collections import Counter
import sys,time,subprocess,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.imaging.archetype_positive_box import candidate_pixel_box
p=load('data/metadata/E530_preregistration_v2.json');verify_bindings(p['bindings']);o=Path('results/E530/v2');o.mkdir(parents=True,exist_ok=False);start=time.monotonic();q=subprocess.run([sys.executable,'-m','unittest','tests.test_archetype_positive_box'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 8 tests' in q.stderr;cases=[]
for denominator,maximum in [(1,4),(2,3)]:
 for width,height in product(range(1,maximum+1),repeat=2):
  for (x0,x1),(y0,y1) in product(combinations([v/denominator for v in range(width*denominator+1)],2),combinations([v/denominator for v in range(height*denominator+1)],2)):
   box=[x0,y0,x1,y1];cases.append(dict(denominator=denominator,width=width,height=height,box=box,result=candidate_pixel_box(box,width,height)))
assert len(cases)==1556;dump(o/'complete_finite_boxes.json',cases);rows=[]
for source in load('results/E528/v2/TRAIN_serialization_and_geometry_readiness.json'):
 image=source['image_identity_gate'];m=image['source_metadata'];base=dict(annotation_id=source['annotation_id'],image_id=source['image_id'],page=image['page'],folio_group=image['folio_group'],image_metadata=m,source_bbox=source['result'].get('bbox'),source_rotation=source['result'].get('rotation_numeric'),status='REFUSED_DOMAIN',result=None)
 try:result=candidate_pixel_box(source['result']['bbox'],int(m['width']),int(m['height']),source['result']['rotation_numeric']);base.update(status='SUPPORTED_CANDIDATE_ONLY',result=result)
 except (ValueError,KeyError,TypeError) as e:base['reason']=str(e)
 rows.append(base)
dump(o/'all_TRAIN_candidate_boxes.json',rows)
def key(r):
 match=re.fullmatch(r'f([1-9][0-9]*)([rv])([1-9][0-9]*)?',r['page']);assert match
 return int(match[1]),0 if match[2]=='r' else 1,int(match[3] or '0'),int(r['image_id']),int(r['annotation_id'])
eligible=sorted([r for r in rows if r['status']=='SUPPORTED_CANDIDATE_ONLY'],key=key);selected=eligible[:1];dump(o/'frozen_first_future_raster_candidate.json',dict(selection_rule='NUMERIC_FOLIO_SIDE_PANEL_IMAGE_ANNOTATION',candidates=selected,before_any_new_native_pixel_access=True,not_fresh_confirmation=True));dump(o/'summary.json',dict(status='pass_execution_arithmetic_only',finite_cases=1556,TRAIN_cases=len(rows),source_domain_statuses=dict(Counter(r['status'] for r in rows)),first_future_raster_candidate=[dict(page=r['page'],image_id=r['image_id'],annotation_id=r['annotation_id']) for r in selected],body_seconds=time.monotonic()-start,no_raster_or_frame_verification=True));print(load(o/'summary.json'),flush=True)
