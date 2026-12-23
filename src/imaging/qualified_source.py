"""Frozen whole-line source qualification; no label cleanup or train/test selection."""
from pathlib import Path
from fractions import Fraction as F
from xml.dom import minidom
import numpy as np
from PIL import Image
from src.corpus.alto_markup import extract
from src.corpus.source_pair_identity import header_metadata
from src.imaging.annotation_geometry import audit_geometry
from src.imaging.qualified_lines import eligibility,ctc_minimum_steps
from src.imaging.polygon_geometry import parse_points,validate_polygon,within_box,polygon_mask,work_estimate,closed_point_inside,overlap_pixels
from src.imaging.line_ctc_control import features,encode
from tools.run_positional_inventory import dump,sha

def children(n,name):return [c for c in n.childNodes if c.nodeType==c.ELEMENT_NODE and (c.localName or c.tagName.split(':')[-1])==name]
def qualify(xml,image_path,outdir,source_id,expected_image_name):
 O=Path(outdir);O.mkdir(parents=True,exist_ok=False);raw=Path(xml).read_bytes();lines=extract(raw);header=header_metadata(raw)
 with Image.open(image_path) as opened:
  size=opened.size;im=opened.copy() if size[0]*size[1]<=100000000 and max(size)<=20000 else None
 frame=header['filename_for_join']==expected_image_name and header['unit_for_comparison']=='pixel' and (F(header['width_fraction']),F(header['height_fraction']))==size and size[0]*size[1]<=100000000 and max(size)<=20000;dump(O/'source_frame.json',dict(source_id=source_id,XML=xml,XML_sha256=sha(xml),image=image_path,image_sha256=sha(image_path),header=header,dimensions=list(size),frame_ready=frame,source_pixels_visually_reviewed=False));
 if not frame or len(lines)>500:raise ValueError('source frame/line cap failed')
 dom=minidom.parseString(raw);nodes=dom.getElementsByTagNameNS('*','TextLine');assert len(nodes)==len(lines);geometry=audit_geometry(lines,size);records=[];parsed={};valid={}
 for i,(line,node,old) in enumerate(zip(lines,nodes,geometry['lines'])):
  assert line['line_id']==node.getAttribute('ID');rec=dict(index=i,source_id=source_id,line_id=line['line_id'],source_strings=line['strings'],raw_attributes=line['attributes'],source_polygon_strings=[p.getAttribute('POINTS') for sh in children(node,'Shape') for p in children(sh,'Polygon')],source_baseline_string=node.getAttribute('BASELINE'),eligibility=eligibility(line['strings']),geometry_ready=False,evaluation_ready=False,reasons=[])
  try:
   if not old['valid'] or not old['contained'] or len(rec['source_polygon_strings'])!=1:raise ValueError('positive contained rectangle and one polygon required')
   pp,syntax=parse_points(rec['source_polygon_strings'][0]);parsed[i]=pp;rec.update(raw_point_fractions=[[str(x),str(y)] for x,y in pp],syntax=syntax,source_raster_box=old['clipped_integer_box'],source_line_box_fraction=old['box_fraction'])
  except (ValueError,ZeroDivisionError) as e:rec['reasons'].append(type(e).__name__+': '+str(e))
  records.append(rec)
 pairwork=sum(len(p)*(len(p)-1)//2 for p in parsed.values());assert pairwork<=1000000,'vector budget failed'
 for i,pp in parsed.items():
  rec=records[i]
  try:
   poly,meta=validate_polygon(pp);box=tuple(F(v) for v in rec['source_line_box_fraction'])
   if not within_box(poly,box) or not within_box(poly,(0,0,*size)):raise ValueError('polygon outside source rectangle/frame')
   rec.update(geometry_ready=True,polygon_stats=meta,canonical_point_fractions=[[str(x),str(y)] for x,y in poly]);valid[i]=poly
   try:
    bp,syntax=parse_points(rec['source_baseline_string']);rec.update(baseline_vertices_total=len(bp),baseline_vertices_inside=sum(closed_point_inside(p,poly) for p in bp),baseline_segments_not_tested=True)
   except (ValueError,ZeroDivisionError) as e:rec['baseline_error']=repr(e)
  except (ValueError,ZeroDivisionError) as e:rec['reasons'].append(type(e).__name__+': '+str(e))
 work=work_estimate(list(valid.values()),[records[i]['source_raster_box'] for i in valid]);dump(O/'preflight.json',dict(raw_vector_pair_checks=pairwork,raster_work=work));assert work['edge_checks']<=3000000 and work['bbox_pixels']<=100000000,'raster budget failed';(O/'masks').mkdir();masks={};coverage=np.zeros((size[1],size[0]),dtype=np.uint16);arrays={}
 for i,poly in valid.items():
  rec=records[i];box=rec['source_raster_box'];mask=polygon_mask(poly,box);p=O/'masks'/f'line_{i:03d}.png';Image.fromarray(mask.astype(np.uint8)*255).save(p);masks[i]=mask;rec.update(mask_path=p.as_posix(),mask_sha256=sha(p),mask_area_pixels=int(mask.sum()));x0,y0,x1,y1=box;coverage[y0:y1,x0:x1]+=mask.astype(np.uint16)
  if not rec['eligibility']['eligible']:rec['reasons'].extend(rec['eligibility']['reasons']);continue
  try:
   if not mask.any():raise ValueError('empty mask')
   X,view=features(np.asarray(im.crop(box).convert('L')),mask);target=encode(rec['eligibility']['codepoints'])
   if len(X)<ctc_minimum_steps(target):raise ValueError('infeasible target/time')
   key=f'line_{i:03d}';arrays[key]=X;rec.update(evaluation_ready=True,feature_key=key,feature_T=len(X),target_codepoints=rec['eligibility']['codepoints'])
  except ValueError as e:rec['reasons'].append('feature_or_feasibility: '+str(e))
 pairs=[dict(i=i,j=j,intersection_pixels=overlap_pixels(masks[i],records[i]['source_raster_box'],masks[j],records[j]['source_raster_box'])) for i,j in geometry['edges'] if i in masks and j in masks];np.savez_compressed(O/'features.npz',**arrays);dump(O/'line_contract.json',records);dump(O/'geometry.json',geometry);dump(O/'candidate_pair_intersections.json',pairs);summary=dict(source_id=source_id,lines=len(lines),text_eligible=sum(z['eligibility']['eligible'] for z in records),geometry_ready=len(valid),ready_rows=len(arrays),whole_rows_excluded=len(lines)-len(arrays),mask_sum_pixels=int(coverage.sum()),union_pixels=int((coverage>0).sum()),multiple_mask_pixels=int((coverage>1).sum()),maximum_coverage=int(coverage.max()),positive_mask_pairs=sum(z['intersection_pixels']>0 for z in pairs),baseline_vertices_outside=sum(z.get('baseline_vertices_total',0)-z.get('baseline_vertices_inside',0) for z in records),ready_reference_characters=sum(len(z['target_codepoints']) for z in records if z['evaluation_ready']),frame_ready=frame,glyph_truth_certified=False,source_text_changed=False);dump(O/'summary.json',summary);return summary
