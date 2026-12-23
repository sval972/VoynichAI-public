from pathlib import Path
import sys,subprocess,time
sys.path.insert(0,str(Path.cwd()))
from PIL import Image,ImageDraw
import numpy as np
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E439_display_coordinates import display_points,repeat_rgb
p=load('data/metadata/E439_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E439/v1');o.mkdir(parents=True,exist_ok=False);start=time.monotonic()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_E439_display_coordinates','tests.test_annotation_geometry'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 20 tests' in q.stderr
future=load('results/E438/v1/fixed_future_view_plan.json')['plan'];box=future['clipped_integer_box'];assert box==p['box'] and not future['clipping_applied'];r=next(r for r in load('results/E438/v1/mapped_records.json') if r['id']==future['selected_id']);assert r['id']==1 and r['source_index']==0;points=display_points(r['mapped_vertices_fraction'],box,p['display_scale'])
with Image.open(p['source_path']) as im:im.load();assert im.mode=='RGB' and list(im.size)==[2412,2375];crop=im.crop(box)
crop_path=o/'original_context.png';crop.save(crop_path);pixels=np.asarray(crop);repeat=repeat_rgb(pixels,p['display_scale']);right=Image.fromarray(repeat.copy());draw=ImageDraw.Draw(right);draw.line(points+[points[0]],fill=tuple(p['line_color']),width=p['line_width']);canvas=np.concatenate([repeat,np.asarray(right)],axis=1);plot=o/'fixed_alignment_diagnostic.png';Image.fromarray(canvas).save(plot)
dump(o/'display_binding.json',dict(status='pass_prepared',source_path=p['source_path'],source_sha256=sha(p['source_path']),selected_id=1,source_index=0,fixed_box=box,original_crop=dict(path=crop_path.as_posix(),sha256=sha(crop_path),size=list(crop.size),mode=crop.mode),diagnostic=dict(path=plot.as_posix(),sha256=sha(plot),size=[canvas.shape[1],canvas.shape[0]],scale=p['display_scale'],panel_semantics=['exact_integer_pixel_replication','same_replication_plus_candidate_polygon'],line_color=p['line_color'],line_width=p['line_width'],closed_display_vertices=[list(q) for q in points]+[list(points[0])],quantization='nearest_integer_exact_rational_half_toward_positive_infinity'),no_source_pixels_altered_in_original_crop=True,no_interpolation_enhancement_mask_or_transcription=True,body_seconds=time.monotonic()-start))
print(dict(prepared=True,crop=list(crop.size),diagnostic=[canvas.shape[1],canvas.shape[0]],candidate_vertices=len(points)))
