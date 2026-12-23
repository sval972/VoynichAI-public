from pathlib import Path
from datetime import datetime,timezone
from fractions import Fraction
import sys,gzip,json
from PIL import Image,ImageDraw
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from src.imaging.annotation_geometry import alto_geometry_header,audit_geometry,select_geometry_review
O=Path('results/E141/v1');r=load('data/metadata/E141_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
source='data/raw/E083_sources/biblia_sample1.xml';raw=Path(source).read_bytes();head=alto_geometry_header(raw);ip='data/raw/E083_sources/biblia_sample1.jpg';im=Image.open(ip);records=[]
with gzip.open('results/E100/v1/lines.jsonl.gz','rt',encoding='utf-8') as f:
 for line in f:
  if ('"source":"'+source+'"') in line or ('"source": "'+source+'"') in line:
   row=json.loads(line);assert row['source']==source;records.append(row)
assert len(records)==65 and [z['line_index'] for z in records]==list(range(65));frame=False;frame_error=None
try:
 frame=len(head['pages'])==1 and [u.strip() for u in head['measurement_units_raw']]==['pixel'] and Fraction(head['pages'][0]['WIDTH'])==im.width and Fraction(head['pages'][0]['HEIGHT'])==im.height
except (KeyError,ValueError,ZeroDivisionError) as e:frame_error=type(e).__name__+': '+str(e)
audit=audit_geometry(records,im.size);selection=select_geometry_review(audit);dump(O/'geometry.json',audit);dump(O/'selection.json',selection);dump(O/'source_frame.json',dict(source_XML=source,source_XML_sha256=sha(source),source_image=ip,source_image_sha256=sha(ip),image_dimensions=list(im.size),raw_header=head,frame_ready=frame,frame_error=frame_error,scaling_applied=False));dump(O/'source_references.json',[dict(line_index=z['line_index'],line_id=z['line_id'],source=z['source'],source_sha256=z['source_sha256'],ledger_path='results/E100/v1/lines.jsonl.gz',ledger_sha256=sha('results/E100/v1/lines.jsonl.gz'),strings=[dict(string_index=s['string_index'],string_id=s['string_id'],content_byte_start=s['content_byte_start'],content_byte_end=s['content_byte_end']) for s in z['strings']]) for z in records]);(O/'crops').mkdir();crops=[];panels=[]
for i in selection['selected']:
 row=audit['lines'][i];box=row.get('clipped_integer_box');label=f"line {i} / {row['line_id']} / overlap degree {row['overlap_degree']} / provisional geometry"
 if box is None:
  crops.append(dict(index=i,status='failed-no-valid-display',reason=row.get('error','empty/outside display'),source_image=ip,source_image_sha256=sha(ip)));panel=Image.new('RGB',(800,65),(250,250,250));ImageDraw.Draw(panel).text((8,8),label+' NO CROP',fill=(0,0,0));panels.append(panel);continue
 crop=im.crop(box);p=O/'crops'/f'line_{i:03d}.png';crop.save(p);crops.append(dict(index=i,line_id=row['line_id'],status='exact-crop',path=p.as_posix(),sha256=sha(p),box=box,unclipped_integer_box=row['unclipped_integer_box'],clipping_applied=row['clipping_applied'],source_image=ip,source_image_sha256=sha(ip)));panel=Image.new('RGB',(max(800,crop.width),crop.height+35),(250,250,250));ImageDraw.Draw(panel).text((8,8),label,fill=(0,0,0));panel.paste(crop.convert('RGB'),(0,35));panels.append(panel)
combined=Image.new('RGB',(max(p.width for p in panels),sum(p.height for p in panels)),(250,250,250));y=0
for p in panels:combined.paste(p,(0,y));y+=p.height
combined.save(O/'selected_review.png');overlay=im.convert('RGB');d=ImageDraw.Draw(overlay)
for z in audit['lines']:
 b=z.get('clipped_integer_box')
 if b:d.rectangle([b[0],b[1],b[2]-1,b[3]-1],outline=(220,40,40) if z['overlap_degree'] else (30,80,220),width=2)
overlay.save(O/'all_line_boxes.png');dump(O/'crop_manifest.json',crops)
summary=dict(lines=65,pairs=len(audit['pairs']),valid_lines=sum(z['valid'] for z in audit['lines']),contained_lines=sum(z['contained'] for z in audit['lines']),positive_overlap_pairs=len(audit['edges']),lines_with_overlap=sum(z['overlap_degree']>0 for z in audit['lines']),components=len(audit['components']),largest_component=max(map(len,audit['components'])),selected_lines=len(selection['selected']),exact_crops=sum(z['status']=='exact-crop' for z in crops),failed_crops=sum(z['status']!='exact-crop' for z in crops),coordinate_frame_ready=frame,primary_rectangle_readiness_prediction_pass=frame and all(z['valid'] and z['contained'] for z in audit['lines']) and not audit['edges']);dump(O/'summary.json',summary);dump(O/'execution.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),known_script_geometry_only=True,text_normalization=False,word_or_character_labels_created=False,final_form_frequency_analysis=False,native_data_used=False,policy_gates_upgraded=False));print(summary)