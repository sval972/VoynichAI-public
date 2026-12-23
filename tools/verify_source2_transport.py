from pathlib import Path
from datetime import datetime,timezone
from fractions import Fraction as F
from xml.dom import minidom
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import sys,struct,zlib,subprocess,json,re,math
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.source2_verification_helpers import distance,greedy,graph_probability,metric,near
from src.imaging.ctc_prefix_beam import prefix_beam
O=Path('results/E154/v1');r=load('data/metadata/E154_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
x=subprocess.run([sys.executable,'-m','unittest','tests.test_source2_acquisition','tests.test_zip_ranges','tests.test_qualified_lines','tests.test_polygon_geometry','tests.test_line_ctc_control','tests.test_nonlinear_ctc','tests.test_ctc_prefix_beam'],capture_output=True,text=True);assert x.returncode==0 and 'Ran 72 tests' in x.stderr
recipe=load('results/E151/v1/sample2_acquisition_recipe.json')['recipe'];acq=load(O/'acquisition.json');assert acq['finished'] and len(acq['attempts'])==2;parts=[]
for a in acq['attempts']:
 body=Path(a['body']['path']);headers=Path(a['headers']['path']);assert sha(body)==a['body']['sha256'] and sha(headers)==a['headers']['sha256'] and body.stat().st_size==a['byte_cap']==a['body']['bytes'];assert a['exit_code']==0 and a['response'].startswith('206 ');values=re.findall(r'(?im)^content-range:\s*bytes ([0-9]+)-([0-9]+)/([0-9]+)',headers.read_text(encoding='utf-8'));assert tuple(map(int,values[-1]))==(*a['range'],recipe['archive_total_bytes']);parts.append(body.read_bytes())
h=struct.unpack('<4s5H3I2H',parts[0]);e=recipe['entry'];assert h[0]==b'PK\x03\x04' and (h[2],h[3],h[6],h[7],h[8])==(e['flags'],e['method'],e['crc32'],e['compressed_bytes'],e['bytes']);n,extra=h[-2:];assert n==43 and extra<=65535 and parts[1][:n].decode('cp437')==e['path'];assert acq['attempts'][0]['range']==recipe['header_range'] and acq['attempts'][1]['range']==[e['offset']+30,e['offset']+30+n+extra+e['compressed_bytes']-1];imagebytes=zlib.decompress(parts[1][n+extra:],-15);assert len(imagebytes)==2325964 and zlib.crc32(imagebytes)==2012205128 and imagebytes==Path(acq['image']['path']).read_bytes() and sha(acq['image']['path'])==acq['image']['sha256'];assert r['frozen_utc']<acq['started_utc']<acq['finished_utc']
raw=Path('data/raw/E083_sources/biblia_sample2.xml').read_bytes();assert b'<!DOCTYPE' not in raw;dom=minidom.parseString(raw);nodes=dom.getElementsByTagName('TextLine');records=load(O/'line_contract.json');plan=load(O/'preimage_plan.json');assert r['frozen_utc']<plan['created_utc']<acq['started_utc'];im=Image.open(acq['image']['path']);assert im.size==(3561,5163) and plan['frame_XML_ready'] and plan['caps_pass'] and len(nodes)==len(records)==50;page=dom.getElementsByTagName('Page')[0];assert (F(page.getAttribute('WIDTH')),F(page.getAttribute('HEIGHT')))==im.size and dom.getElementsByTagName('MeasurementUnit')[0].firstChild.data=='pixel'

def children(n,name):return [c for c in n.childNodes if c.nodeType==c.ELEMENT_NODE and (c.localName or c.tagName.split(':')[-1])==name]
def parse(s):
 parts=s.split()
 if all(',' not in p for p in parts):values=[F(p) for p in parts];assert len(values)%2==0;return list(zip(values[::2],values[1::2]))
 assert all(p.count(',')==1 for p in parts);return [tuple(map(F,p.split(','))) for p in parts]
def contains(p,poly):
 x,y=p;n=0
 for a,b in zip(poly,poly[1:]+poly[:1]):
  determinant=(b[0]-a[0])*(y-a[1])-(b[1]-a[1])*(x-a[0])
  if determinant==0 and min(a[0],b[0])<=x<=max(a[0],b[0]) and min(a[1],b[1])<=y<=max(a[1],b[1]):return True
  if (a[1]>y)!=(b[1]>y):n+=x<a[0]+(y-a[1])*(b[0]-a[0])/(b[1]-a[1])
 return bool(n%2)
coverage=np.zeros((im.height,im.width),dtype=np.uint16);masks={};Fstored=np.load(O/'features.npz');recomputed={};pairwork=0;edgework=0;pixels=0;texteligible=0;maximum_feature_difference=0
for i,(node,rec) in enumerate(zip(nodes,records)):
 assert rec['index']==i and rec['line_id']==node.getAttribute('ID');ss=children(node,'String');contents=[s.getAttribute('CONTENT') for s in ss];assert contents==[s['content'] for s in rec['source_strings']];eligible=len(contents)==1 and any(0x5d0<=ord(c)<=0x5ea or ord(c)==0xfb4f for c in contents[0]) and all(0x5d0<=ord(c)<=0x5ea or ord(c) in (0xfb4f,32) for c in contents[0]);assert rec['eligibility']['eligible']==eligible;texteligible+=eligible
 if len(contents)==1:assert rec['eligibility']['codepoints']==list(map(ord,contents[0]))
 attrs={k:node.getAttribute(k) for k in ('HPOS','VPOS','WIDTH','HEIGHT')};assert all(rec['raw_attributes'][k]==v for k,v in attrs.items());x,y,w,h=[F(attrs[k]) for k in attrs];box=[math.floor(x),math.floor(y),math.ceil(x+w),math.ceil(y+h)];assert x>=0 and y>=0 and w>0 and h>0 and x+w<=im.width and y+h<=im.height and rec['source_raster_box']==box
 ps=[p for sh in children(node,'Shape') for p in children(sh,'Polygon')];assert len(ps)==1 and rec['source_polygon_strings']==[ps[0].getAttribute('POINTS')];poly=parse(ps[0].getAttribute('POINTS'));pairwork+=len(poly)*(len(poly)-1)//2;clean=[]
 for p in poly:
  if not clean or p!=clean[-1]:clean.append(p)
 while len(clean)>1 and clean[-1]==clean[0]:clean.pop()
 assert rec['canonical_point_fractions']==[[str(a),str(b)] for a,b in clean] and rec['geometry_ready'] and all(x<=a<=x+w and y<=b<=y+h for a,b in clean);area=abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(clean,clean[1:]+clean[:1])))/2;assert area>0 and rec['polygon_stats']['area_fraction']==str(area)
 x0,y0,x1,y1=box;mask=np.zeros((y1-y0,x1-x0),dtype=bool);centers=2*np.arange(x0,x1,dtype=np.int64)+1
 for yy in range(y0,y1):
  cy=F(2*yy+1,2)
  for a,b in zip(clean,clean[1:]+clean[:1]):
   if (a[1]>cy)!=(b[1]>cy):
    cross=a[0]+(cy-a[1])*(b[0]-a[0])/(b[1]-a[1]);assert max(abs(int(centers[0])),abs(int(centers[-1])))*cross.denominator<2**63 and abs(2*cross.numerator)<2**63;mask[yy-y0]^=(centers*cross.denominator<2*cross.numerator)
 stored=np.asarray(Image.open(rec['mask_path']));assert np.array_equal(stored,mask.astype(np.uint8)*255) and sha(rec['mask_path'])==rec['mask_sha256'] and int(mask.sum())==rec['mask_area_pixels'];masks[i]=mask;coverage[y0:y1,x0:x1]+=mask.astype(np.uint16);pixels+=mask.size;edgework+=len(clean)*(y1-y0);bp=parse(node.getAttribute('BASELINE'));assert rec['source_baseline_string']==node.getAttribute('BASELINE') and rec['baseline_vertices_total']==len(bp) and rec['baseline_vertices_inside']==sum(contains(p,clean) for p in bp)
 if not eligible:assert not rec['evaluation_ready'];continue
 gray=np.asarray(im.crop(box).convert('L')).copy();gray[~mask]=255;outwidth=max(1,round(gray.shape[1]*32/gray.shape[0]));assert outwidth<=1024;view=np.asarray(Image.fromarray(gray).resize((outwidth,32),Image.Resampling.BILINEAR).transpose(Image.Transpose.FLIP_LEFT_RIGHT));ink=1-view.astype(float)/255
 if outwidth%2:ink=np.pad(ink,((0,0),(0,1)))
 T=ink.shape[1]//2;base=np.zeros((T,8))
 for t in range(T):
  for band in range(8):base[t,band]=ink[4*band:4*band+4,2*t:2*t+2].mean()
 X=np.ones((T,41));X[:,:40]=0
 for t in range(T):
  for j,offset in enumerate(range(-2,3)):
   if 0<=t+offset<T:X[t,8*j:8*j+8]=base[t+offset]
 target=list(map(ord,contents[0]));minimum=len(target)+sum(a==b for a,b in zip(target,target[1:]));assert T>=minimum and mask.any() and rec['evaluation_ready'] and rec['feature_T']==T;difference=float(np.max(np.abs(Fstored[f'line_{i:03d}']-X)));maximum_feature_difference=max(maximum_feature_difference,difference);assert np.allclose(Fstored[f'line_{i:03d}'],X,rtol=0,atol=5e-15),(i,difference);recomputed[i]=X
assert set(Fstored.files)=={f'line_{i:03d}' for i in recomputed};work=plan['raster_work'];assert work['edge_checks']==edgework<=3000000 and work['bbox_pixels']==pixels<=100000000 and plan['raw_vector_pair_checks']==pairwork<=1000000
support=load(O/'support_summary.json');assert support['mask_sum_pixels']==int(coverage.sum()) and support['union_pixels']==int((coverage>0).sum()) and support['multiple_mask_pixels']==int((coverage>1).sum()) and support['maximum_coverage']==int(coverage.max());geometry=load(O/'geometry.json');edges=[]
for i in range(50):
 for j in range(i+1,50):
  a=records[i]['source_raster_box'];b=records[j]['source_raster_box'];x0=max(a[0],b[0]);y0=max(a[1],b[1]);x1=min(a[2],b[2]);y1=min(a[3],b[3])
  if x1>x0 and y1>y0:edges.append([i,j])
assert geometry['edges']==edges;pairs=load(O/'candidate_pair_intersections.json');assert [[z['i'],z['j']] for z in pairs]==edges
for z in pairs:
 i,j=z['i'],z['j'];a=records[i]['source_raster_box'];b=records[j]['source_raster_box'];x0=max(a[0],b[0]);y0=max(a[1],b[1]);x1=min(a[2],b[2]);y1=min(a[3],b[3]);assert z['intersection_pixels']==int((masks[i][y0-a[1]:y1-a[1],x0-a[0]:x1-a[0]]&masks[j][y0-b[1]:y1-b[1],x0-b[0]:x1-b[0]]).sum())
assert support['positive_mask_pairs']==sum(z['intersection_pixels']>0 for z in pairs)
print(dict(verified_masks=50,features=len(recomputed),pixels=pixels),flush=True)
model=np.load(r['final_model_path']);assert sha(r['final_model_path'])==r['final_model_sha256'];alphabet=[None,32]+list(range(0x5d0,0x5eb))+[0xfb4f];mapping={v:k for k,v in enumerate(alphabet) if v is not None};outputs=[json.loads(s) for s in (O/'outputs.jsonl').read_text(encoding='utf-8').splitlines()];expected=[(arm,mode,role,i) for arm in ('paired','mispaired') for mode in ('greedy','beam32') for role in ('source2_transport','matched_software_blank') for i in recomputed];assert [(z['arm'],z['mode'],z['role'],z['index']) for z in outputs]==expected[:len(outputs)];probchecks=0;bounds=0
for n,out in enumerate(outputs):
 X=recomputed[out['index']].copy();target=[mapping[c] for c in records[out['index']]['eligibility']['codepoints']]
 if out['role']=='matched_software_blank':X[:,:-1]=0;target=[]
 hidden=np.tanh(np.dot(X,model[out['arm']+'_W1']));a=np.dot(np.concatenate((hidden,np.ones((len(hidden),1))),axis=1),model[out['arm']+'_W2']);pred=[mapping[c] for c in out['predicted_codepoints']];assert out['target_codepoints']==[alphabet[k] for k in target] and out['target_length']==len(target) and out['decoded_length']==len(pred) and out['edit_errors']==distance(target,pred);assert abs(out['reference_CTC_loss']+graph_probability(a,target))<1e-8 and abs(out['exact_selected_log_probability']-graph_probability(a,pred))<1e-8;probchecks+=2
 if out['mode']=='greedy':assert pred==greedy(a) and out['beam'] is None
 else:
  beam=prefix_beam(a,32);assert beam['labels']==pred==out['beam']['labels'] and abs(beam['stored_log_probability']-out['beam']['stored_log_probability'])<1e-8
  for h in out['beam']['hypotheses']:assert h['stored_log_probability']<=graph_probability(a,h['labels'])+1e-8;bounds+=1
 if (n+1)%68==0:print(dict(verified_outputs=n+1,total=len(outputs)),flush=True)
metrics=load(O/'metrics.json');assert len(metrics)==8
for m in metrics:near({k:v for k,v in m.items() if k not in ('arm','mode','role')},metric([z for z in outputs if (z['arm'],z['mode'],z['role'])==(m['arm'],m['mode'],m['role'])]))
s=load(O/'summary.json');pair=next(m for m in metrics if (m['arm'],m['mode'],m['role'])==('paired','beam32','source2_transport'));wrong=next(m for m in metrics if (m['arm'],m['mode'],m['role'])==('mispaired','beam32','source2_transport'));full=len(outputs)==8*len(recomputed) and len(recomputed)>0;null=full and all(m['nonempty_outputs']==0 and m['lines']==len(recomputed) for m in metrics if m['arm']=='paired' and m['role']=='matched_software_blank');transport=full and pair['edit_errors']<wrong['edit_errors'];assert s['ready_rows']==len(recomputed) and s['text_eligible']==texteligible and s['excluded_rows']==50-len(recomputed) and s['outputs']==len(outputs) and s['full_budget_completed']==full and s['image_pair_transport_pass']==transport and s['empty_input_refusal_pass']==null and s['primary_transport_prediction_pass']==(transport and null) and s['stronger_readiness_marker_pass']==(full and pair['CER']<=.5) and not s['source2_used_for_training'] and not s['new_native_data'] and not s['visual_review_before_evaluation'];prior=prior_checks();dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fixture_tests=72,exact_archive_member_independently_checked=True,source_lines=50,full_masks_independently_reconstructed=50,raster_pixels=pixels,maximum_independent_feature_difference=maximum_feature_difference,features_independently_reconstructed=len(recomputed),candidate_pairs=len(pairs),outputs_verified=len(outputs),metric_aggregates=8,independent_forward_graph_probabilities=probchecks,pruned_hypothesis_bounds_checked=bounds,prior_unique_hash_checks=len(prior),model_refitted=False,visual_source_review=False,new_native_data=False));print(load(O/'validation.json'))
