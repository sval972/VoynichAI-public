from pathlib import Path
from datetime import datetime,timezone
from xml.dom import minidom
from fractions import Fraction as F
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import sys,time,json
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.acquire_source2_member import acquire
from src.corpus.alto_markup import extract
from src.imaging.qualified_lines import eligibility,ctc_minimum_steps
from src.imaging.annotation_geometry import annotation_box,contained,display_box,alto_geometry_header,audit_geometry
from src.imaging.polygon_geometry import parse_points,validate_polygon,within_box,polygon_mask,work_estimate,closed_point_inside,overlap_pixels
from src.imaging.line_ctc_control import features,encode
from src.imaging.nonlinear_scores import score_example,aggregate
O=Path('results/E154/v1');r=load('data/metadata/E154_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
started=time.perf_counter();recipe=load('results/E151/v1/sample2_acquisition_recipe.json');source=recipe['source_XML'];raw=Path(source).read_bytes();lines=extract(raw);assert len(lines)==50 and b'<!DOCTYPE' not in raw;dom=minidom.parseString(raw);nodes=dom.getElementsByTagName('TextLine');assert len(nodes)==50;size=(3561,5163);header=alto_geometry_header(raw);frame_xml=len(header['pages'])==1 and header['measurement_units_raw']==['pixel'] and (F(header['pages'][0]['WIDTH']),F(header['pages'][0]['HEIGHT']))==size;geometry=audit_geometry(lines,size);records=[];parsed={};valid={}

def children(n,name):return [c for c in n.childNodes if c.nodeType==c.ELEMENT_NODE and (c.localName or c.tagName.split(':')[-1])==name]
for i,(line,node,old) in enumerate(zip(lines,nodes,geometry['lines'])):
 assert line['line_id']==node.getAttribute('ID');e=eligibility(line['strings']);points=[p.getAttribute('POINTS') for sh in children(node,'Shape') for p in children(sh,'Polygon')];rec=dict(index=i,line_id=line['line_id'],source=source,source_sha256=sha(source),source_strings=line['strings'],raw_attributes=line['attributes'],eligibility=e,source_polygon_strings=points,source_baseline_string=node.getAttribute('BASELINE'),geometry_ready=False,reasons=[])
 try:
  if not old['valid'] or not old['contained'] or len(points)!=1:raise ValueError('requires contained positive rectangle and one polygon')
  pp,syntax=parse_points(points[0]);parsed[i]=pp;rec.update(raw_point_fractions=[[str(x),str(y)] for x,y in pp],syntax=syntax,source_raster_box=old['clipped_integer_box'],source_line_box_fraction=old['box_fraction'])
 except (ValueError,ZeroDivisionError) as ex:rec['reasons'].append(type(ex).__name__+': '+str(ex))
 records.append(rec)
vector_work=sum(len(p)*(len(p)-1)//2 for p in parsed.values());vector_pass=vector_work<=1000000
if vector_pass:
 for i,pp in parsed.items():
  rec=records[i]
  try:
   poly,meta=validate_polygon(pp);box=tuple(F(v) for v in rec['source_line_box_fraction']);assert within_box(poly,box) and within_box(poly,(0,0,*size));rec.update(geometry_ready=True,polygon_stats=meta,canonical_point_fractions=[[str(x),str(y)] for x,y in poly]);valid[i]=poly
   try:
    bp,bs=parse_points(rec['source_baseline_string']);rec.update(baseline_vertices_total=len(bp),baseline_vertices_inside=sum(closed_point_inside(p,poly) for p in bp),baseline_segments_not_tested=True)
   except (ValueError,ZeroDivisionError) as ex:rec['baseline_error']=repr(ex)
  except (ValueError,ZeroDivisionError,AssertionError) as ex:rec['reasons'].append(type(ex).__name__+': '+str(ex))
work=work_estimate(list(valid.values()),[records[i]['source_raster_box'] for i in valid]);caps=vector_pass and work['edge_checks']<=3000000 and work['bbox_pixels']<=100000000;dump(O/'preimage_plan.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),frame_XML=header,frame_XML_ready=frame_xml,raw_vector_pair_checks=vector_work,raster_work=work,caps_pass=caps,records=records,source2_pixels_not_acquired=True));assert frame_xml and caps,'Frame/geometry cap failed before acquisition'
image_path=acquire(recipe['recipe'],'data/raw/E154_sources',O/'acquisition.json');image=Image.open(image_path);frame=image.size==size;dump(O/'source_frame.json',dict(image_path=image_path.as_posix(),image_sha256=sha(image_path),dimensions=list(image.size),mode=image.mode,frame_ready=frame,prior_visual_review=False));assert frame
(O/'masks').mkdir();masks={};coverage=np.zeros((size[1],size[0]),dtype=np.uint16);features_dict={};ready=[]
for i,poly in valid.items():
 rec=records[i];box=rec['source_raster_box'];mask=polygon_mask(poly,box);p=O/'masks'/f'line_{i:03d}.png';Image.fromarray(mask.astype(np.uint8)*255).save(p);masks[i]=mask;rec.update(mask_path=p.as_posix(),mask_sha256=sha(p),mask_area_pixels=int(mask.sum()));x0,y0,x1,y1=box;coverage[y0:y1,x0:x1]+=mask.astype(np.uint16)
 if not rec['eligibility']['eligible']:rec['reasons'].extend(rec['eligibility']['reasons']);continue
 try:
  if not mask.any():raise ValueError('empty polygon support')
  X,view=features(np.asarray(image.crop(box).convert('L')),mask);target=encode(rec['eligibility']['codepoints'])
  if len(X)<ctc_minimum_steps(target):raise ValueError('infeasible CTC target/time')
  features_dict[f'line_{i:03d}']=X;rec.update(evaluation_ready=True,feature_T=len(X),feature_key=f'line_{i:03d}');ready.append(dict(index=i,role='source2_transport',features=X,target_labels=target))
 except ValueError as ex:rec['reasons'].append('feature_or_feasibility: '+str(ex))
for rec in records:rec.setdefault('evaluation_ready',False)
np.savez_compressed(O/'features.npz',**features_dict);pairs=[dict(i=i,j=j,intersection_pixels=overlap_pixels(masks[i],records[i]['source_raster_box'],masks[j],records[j]['source_raster_box'])) for i,j in geometry['edges'] if i in masks and j in masks];dump(O/'candidate_pair_intersections.json',pairs);dump(O/'line_contract.json',records);dump(O/'support_summary.json',dict(mask_sum_pixels=int(coverage.sum()),union_pixels=int((coverage>0).sum()),multiple_mask_pixels=int((coverage>1).sum()),maximum_coverage=int(coverage.max()),positive_mask_pairs=sum(z['intersection_pixels']>0 for z in pairs),baseline_vertices_outside=sum(z.get('baseline_vertices_total',0)-z.get('baseline_vertices_inside',0) for z in records)));dump(O/'geometry.json',geometry)
model=np.load(r['final_model_path']);parameters={arm:{name:model[arm+'_'+name] for name in ('W1','W2')} for arm in ('paired','mispaired')};blanks=[]
for row in ready:X=np.zeros_like(row['features']);X[:,-1]=1;blanks.append(dict(index=row['index'],role='matched_software_blank',features=X,target_labels=[]))
tasks=[(arm,mode,row) for arm in parameters for mode in ('greedy','beam32') for row in ready+blanks];outputs=[]
with (O/'outputs.jsonl').open('x',encoding='utf-8') as f:
 for arm,mode,row in tasks:
  out=dict(arm=arm,**score_example(row,parameters[arm],mode));outputs.append(out);f.write(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n');f.flush()
  if len(outputs)%40==0:print(dict(completed=len(outputs),planned=len(tasks),seconds=round(time.perf_counter()-started,2)),flush=True)
  if time.perf_counter()-started>=600:break
metrics=[dict(arm=arm,mode=mode,role=role,**aggregate([z for z in outputs if (z['arm'],z['mode'],z['role'])==(arm,mode,role)])) for arm in parameters for mode in ('greedy','beam32') for role in ('source2_transport','matched_software_blank')];dump(O/'metrics.json',metrics)
pair=next(z for z in metrics if (z['arm'],z['mode'],z['role'])==('paired','beam32','source2_transport'));wrong=next(z for z in metrics if (z['arm'],z['mode'],z['role'])==('mispaired','beam32','source2_transport'));full=len(outputs)==len(tasks) and len(ready)>0;null=full and all(z['nonempty_outputs']==0 and z['lines']==len(ready) for z in metrics if z['arm']=='paired' and z['role']=='matched_software_blank');transport=full and pair['edit_errors']<wrong['edit_errors'];readiness=full and pair['CER']<=.5;summary=dict(source_lines=50,text_eligible=sum(z['eligibility']['eligible'] for z in records),geometry_ready=len(valid),ready_rows=len(ready),excluded_rows=50-len(ready),outputs=len(outputs),planned_outputs=len(tasks),full_budget_completed=full,paired_beam32=pair,mispaired_beam32=wrong,image_pair_transport_pass=transport,empty_input_refusal_pass=null,primary_transport_prediction_pass=transport and null,stronger_readiness_marker_pass=readiness,source2_text_already_exposed=True,source2_first_pixel_exposure=True,source2_used_for_training=False,new_native_data=False,visual_review_before_evaluation=False);dump(O/'summary.json',summary);dump(O/'execution.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),seconds=time.perf_counter()-started,CPU_only=True,total_new_artifact_bytes=sum(p.stat().st_size for p in O.rglob('*') if p.is_file())+sum(p.stat().st_size for p in Path('data/raw/E154_sources').rglob('*') if p.is_file())));print(summary,flush=True)
