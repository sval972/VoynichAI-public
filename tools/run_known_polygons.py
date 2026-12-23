from pathlib import Path
from datetime import datetime,timezone
from fractions import Fraction as F
from xml.dom import minidom
import sys,time
import numpy as np
from PIL import Image,ImageDraw
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from src.imaging.polygon_geometry import parse_points,validate_polygon,closed_point_inside,within_box,polygon_mask,overlap_pixels,work_estimate
O=Path('results/E142/v1');r=load('data/metadata/E142_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
started=time.perf_counter();raw=Path('data/raw/E083_sources/biblia_sample1.xml').read_bytes();assert b'<!DOCTYPE' not in raw;dom=minidom.parseString(raw);nodes=dom.getElementsByTagName('TextLine');prior=load('results/E141/v1/geometry.json');frame=load('results/E141/v1/source_frame.json');assert len(nodes)==65 and frame['frame_ready'];records=[];parsed={};baselines={}
def children(node,name):return [c for c in node.childNodes if c.nodeType==c.ELEMENT_NODE and (c.localName or c.tagName.split(':')[-1])==name]
for i,(node,old) in enumerate(zip(nodes,prior['lines'])):
 assert node.getAttribute('ID')==old['line_id'];candidates=[p for sh in children(node,'Shape') for p in children(sh,'Polygon')];source_points=[p.getAttribute('POINTS') for p in candidates];baseline=node.getAttribute('BASELINE');rec=dict(index=i,line_id=old['line_id'],source_polygon_strings=source_points,source_baseline_string=baseline,source_XML_sha256=sha('data/raw/E083_sources/biblia_sample1.xml'),source_line_box_fraction=old['box_fraction'],source_raster_box=old['clipped_integer_box'],geometry_ready=False,parsed=False)
 try:
  if len(source_points)!=1:raise ValueError('requires exactly one direct source polygon')
  points,syntax=parse_points(source_points[0]);rec.update(parsed=True,syntax=syntax,raw_point_fractions=[[str(x),str(y)] for x,y in points]);parsed[i]=points
 except (ValueError,ZeroDivisionError) as e:rec['polygon_error']=type(e).__name__+': '+str(e)
 try:
  bp,bs=parse_points(baseline)
  if len(bp)<2:raise ValueError('baseline requires>=2vertices')
  rec.update(baseline_parsed=True,baseline_syntax=bs,baseline_point_fractions=[[str(x),str(y)] for x,y in bp]);baselines[i]=bp
 except (ValueError,ZeroDivisionError) as e:rec.update(baseline_parsed=False,baseline_error=type(e).__name__+': '+str(e))
 records.append(rec)
raw_pair_work=sum(len(p)*(len(p)-1)//2 for p in parsed.values());vector_cap_pass=raw_pair_work<=r['caps']['pair_checks'];valid={}
if vector_cap_pass:
 for i,points in parsed.items():
  rec=records[i]
  try:
   poly,meta=validate_polygon(points);box=tuple(F(v) for v in rec['source_line_box_fraction']);inside=within_box(poly,box) and within_box(poly,(0,0,*frame['image_dimensions']));rec.update(polygon_stats=meta,canonical_point_fractions=[[str(x),str(y)] for x,y in poly],polygon_contained=inside,nondegenerate_simple=True,geometry_ready=inside)
   if not inside:raise ValueError('source polygon outside declared line/frame')
   valid[i]=poly
   if i in baselines:
    flags=[closed_point_inside(p,poly) for p in baselines[i]];rec.update(baseline_vertices_total=len(flags),baseline_vertices_inside=sum(flags),baseline_all_vertices_inside=all(flags),baseline_vertices_tested_closed_boundary=True,baseline_segments_not_tested=True)
  except (ValueError,ZeroDivisionError) as e:rec['polygon_error']=type(e).__name__+': '+str(e)
else:
 for rec in records:rec['polygon_error']='Source vector pair-work limit; no simplicity/raster result'
boxes=[records[i]['source_raster_box'] for i in valid];work=work_estimate(list(valid.values()),boxes);raster_cap_pass=vector_cap_pass and work['edge_checks']<=r['caps']['edge_checks'] and work['bbox_pixels']<=r['caps']['bbox_pixels'];dump(O/'preflight.json',dict(raw_vector_pair_checks=raw_pair_work,vector_cap_pass=vector_cap_pass,raster_work=work,raster_cap_pass=raster_cap_pass,parsed_polygons=len(parsed),valid_source_polygons=len(valid),created_utc=datetime.now(timezone.utc).isoformat()));(O/'masks').mkdir();masks={};coverage=np.zeros((frame['image_dimensions'][1],frame['image_dimensions'][0]),dtype=np.uint16)
if raster_cap_pass:
 for i,poly in valid.items():
  box=records[i]['source_raster_box'];mask=polygon_mask(poly,box);p=O/'masks'/f'line_{i:03d}.png';Image.fromarray(mask.astype(np.uint8)*255).save(p);masks[i]=mask;records[i].update(mask_path=p.as_posix(),mask_sha256=sha(p),mask_area_pixels=int(mask.sum()));x0,y0,x1,y1=box;coverage[y0:y1,x0:x1]+=mask.astype(np.uint16)
pairs=[]
for i,j in prior['edges']:
 if i in masks and j in masks:pairs.append(dict(i=i,j=j,defined=True,intersection_pixels=overlap_pixels(masks[i],records[i]['source_raster_box'],masks[j],records[j]['source_raster_box'])))
 else:pairs.append(dict(i=i,j=j,defined=False,intersection_pixels=None))
np.savez_compressed(O/'coverage_counts.npz',coverage=coverage);dump(O/'source_polygons.json',records);dump(O/'candidate_pair_intersections.json',pairs)
selected=load('results/E141/v1/selection.json')['selected'];original=Image.open('data/raw/E083_sources/biblia_sample1.jpg');panels=[];views=[]
for i in selected:
 rec=records[i];box=rec['source_raster_box'];raw_crop=original.crop(box).convert('RGB');width=min(1000,raw_crop.width);height=max(1,round(raw_crop.height*width/raw_crop.width));source_preview=raw_crop.resize((width,height),Image.Resampling.LANCZOS);mask=masks.get(i);mask_im=Image.fromarray(mask.astype(np.uint8)*255).convert('RGB') if mask is not None else Image.new('RGB',raw_crop.size,(0,0,0));masked=np.asarray(raw_crop).copy()
 if mask is not None:masked[~mask]=(250,250,250)
 else:masked[:]=(250,250,250)
 masked_im=Image.fromarray(masked);panel=Image.new('RGB',(width*3,height+35),(250,250,250));d=ImageDraw.Draw(panel);d.text((8,8),f'line {i} / raw source | source mask | masked display (provisional, no glyph truth)',fill=(0,0,0));panel.paste(source_preview,(0,35));panel.paste(mask_im.resize((width,height),Image.Resampling.NEAREST),(width,35));panel.paste(masked_im.resize((width,height),Image.Resampling.LANCZOS),(width*2,35));p=O/f'line_{i:03d}_preview.png';panel.save(p);views.append(dict(index=i,path=p.as_posix(),sha256=sha(p),dimensions=list(panel.size),display_width_per_arm=width,downscaled_display_only=True,source_mask_valid=mask is not None));panels.append(panel)
combined=Image.new('RGB',(max(p.width for p in panels),sum(p.height for p in panels)),(250,250,250));y=0
for p in panels:combined.paste(p,(0,y));y+=p.height
combined.save(O/'polygon_review.png');dump(O/'view_manifest.json',views)
summary=dict(lines=65,source_single_polygons=sum(len(z['source_polygon_strings'])==1 for z in records),parsed_polygons=len(parsed),valid_contained_source_polygons=len(valid),parsed_baselines=len(baselines),baselines_all_vertices_inside=sum(z.get('baseline_all_vertices_inside',False) for z in records),raster_masks=len(masks),candidate_rectangle_pairs=len(pairs),defined_mask_pairs=sum(z['defined'] for z in pairs),positive_mask_pairs=sum(z['defined'] and z['intersection_pixels']>0 for z in pairs),mask_sum_pixels=int(coverage.sum()),union_support_pixels=int((coverage>0).sum()),pixels_with_multiple_masks=int((coverage>1).sum()),maximum_mask_coverage=int(coverage.max()),primary_source_support_prediction_pass=len(valid)==len(masks)==65 and all(z['defined'] and z['intersection_pixels']==0 for z in pairs));dump(O/'summary.json',summary);dump(O/'execution.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),seconds=time.perf_counter()-started,source_geometry_only=True,glyph_labels_created=False,source_text_modified=False,policy_gates_upgraded=False,new_native_data=False,total_new_file_bytes=sum(p.stat().st_size for p in O.rglob('*') if p.is_file())));print(dict(summary=summary,work=work,seconds=time.perf_counter()-started))