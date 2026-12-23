from pathlib import Path
from datetime import datetime,timezone
from fractions import Fraction as F
from math import floor,ceil
from xml.dom import minidom
import sys,gzip,json,subprocess
import numpy as np
from PIL import Image,ImageChops
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/E141/v1');r=load('data/metadata/E141_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
x=subprocess.run([sys.executable,'-m','unittest','tests.test_annotation_geometry','tests.test_alto_markup','tests.test_line_support'],capture_output=True,text=True);assert x.returncode==0 and 'Ran 35 tests' in x.stderr
raw=Path('data/raw/E083_sources/biblia_sample1.xml').read_bytes();assert b'<!DOCTYPE' not in raw;dom=minidom.parseString(raw);lines=dom.getElementsByTagName('TextLine');assert len(lines)==65;source='data/raw/E083_sources/biblia_sample1.xml';records=[]
with gzip.open('results/E100/v1/lines.jsonl.gz','rt',encoding='utf-8') as f:
 for s in f:
  if ('"source":"'+source+'"') in s or ('"source": "'+source+'"') in s:records.append(json.loads(s))
audit=load(O/'geometry.json');refs=load(O/'source_references.json');boxes=[];areas=[];im=Image.open('data/raw/E083_sources/biblia_sample1.jpg');frame=load(O/'source_frame.json');pg=dom.getElementsByTagName('Page');assert len(pg)==1 and F(pg[0].getAttribute('WIDTH'))==im.width and F(pg[0].getAttribute('HEIGHT'))==im.height;assert dom.getElementsByTagName('MeasurementUnit')[0].firstChild.nodeValue.strip()=='pixel';assert frame['frame_ready'] and not frame['scaling_applied'] and frame['source_XML_sha256']==sha(source) and frame['source_image_sha256']==sha(frame['source_image'])
for i,(node,row,rec,ref) in enumerate(zip(lines,audit['lines'],records,refs)):
 attrs={k:node.getAttribute(k) for k in node.attributes.keys()};assert attrs==row['raw_attributes']==rec['attributes'];assert node.getAttribute('ID')==row['line_id']==ref['line_id']==rec['line_id'];x,y,w,h=[F(attrs[k]) for k in ['HPOS','VPOS','WIDTH','HEIGHT']];b=(x,y,x+w,y+h);assert w>0 and h>0 and 0<=x<x+w<=im.width and 0<=y<y+h<=im.height;assert row['valid'] and row['contained'] and row['box_fraction']==[str(v) for v in b] and row['area_fraction']==str(w*h);boxes.append(b);areas.append(w*h);expected=[floor(x),floor(y),ceil(x+w),ceil(y+h)];assert row['unclipped_integer_box']==row['clipped_integer_box']==expected and not row['clipping_applied']
 assert ref['ledger_sha256']==sha(ref['ledger_path']) and ref['source_sha256']==sha(source)
 for s,q in zip(rec['strings'],ref['strings']):
  assert q['content_byte_start']==s['content_byte_start'] and q['content_byte_end']==s['content_byte_end'] and raw[q['content_byte_start']:q['content_byte_end']].decode('utf-8')==s['raw_content_utf8']
edges=[];sums=[F(0)]*65;degrees=[0]*65;index=0
for i in range(65):
 for j in range(i+1,65):
  a=boxes[i];b=boxes[j];left=max(a[0],b[0]);top=max(a[1],b[1]);right=min(a[2],b[2]);bottom=min(a[3],b[3]);area=(right-left)*(bottom-top) if right>left and bottom>top else F(0);p=audit['pairs'][index];index+=1;assert p['i']==i and p['j']==j and p['defined'] and p['area_fraction']==str(area);assert p['box_fraction']==([str(v) for v in (left,top,right,bottom)] if area else None)
  if area:edges.append([i,j]);degrees[i]+=1;degrees[j]+=1;sums[i]+=area;sums[j]+=area
assert index==2080 and len(edges)==63 and audit['edges']==edges
for i,z in enumerate(audit['lines']):assert z['overlap_degree']==degrees[i] and z['pairwise_area_sum_fraction']==str(sums[i]) and z['pairwise_area_sum_is_not_union']
unseen=set(range(65));groups=[]
while unseen:
 first=min(unseen);group={first};changed=True
 while changed:
  changed=False
  for i,j in edges:
   if i in group or j in group:
    old=len(group);group.update([i,j]);changed|=len(group)>old
 groups.append(sorted(group));unseen-=group
assert groups==audit['components'] and sorted(map(len,groups))==[32,33]
selection=load(O/'selection.json');overlap=sorted([i for i in range(65) if sums[i]>0],key=lambda i:(-sums[i],i))[:4];expected=sorted(set([0,1,2,3]+overlap));assert selection['largest_overlap']==overlap and selection['selected']==expected and selection['invalid_or_outside']==[]
manifest=load(O/'crop_manifest.json');assert len(manifest)==8
for c in manifest:
 assert c['status']=='exact-crop' and sha(c['path'])==c['sha256'] and sha(c['source_image'])==c['source_image_sha256'] and c['box']==audit['lines'][c['index']]['clipped_integer_box'];assert ImageChops.difference(im.crop(c['box']),Image.open(c['path'])).getbbox() is None
ops=load(O/'operations.json');assert ops['actual_new_PNG_bytes']==sum(p.stat().st_size for p in O.rglob('*.png'))==16785059 and not ops['storage_estimate_met'] and ops['additional_selected_external_lines']==[24,25,55,56];s=load(O/'summary.json');assert s['lines']==65 and s['positive_overlap_pairs']==63 and s['lines_with_overlap']==65 and s['coordinate_frame_ready'] and not s['primary_rectangle_readiness_prediction_pass'];assert r['frozen_utc']<load(O/'execution.json')['created_utc'];assert not load(O/'execution.json')['policy_gates_upgraded']
prior=prior_checks();dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fixture_tests=35,source_line_boxes=65,exact_pair_intersections=2080,positive_overlap_pairs=63,source_text_span_links=65,selected_exact_crops=8,component_sizes=[33,32],storage_estimate_exceeded_disclosed=True,prior_unique_hash_checks=len(prior),glyph_truth_certified=False,native_data_used=False));print(load(O/'validation.json'))