from pathlib import Path
from fractions import Fraction
import sys
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from PIL import Image,ImageDraw
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E445_preregistration.json');f=load('data/metadata/E445_pre_view_display_binding_v1.json');verify_bindings(p['bindings']);verify_bindings(f['bindings']);o=Path('results/E445/v1');assert not (o/'independent_alignment_display_audit.json').exists();b=load(o/'display_binding.json');x0,y0,x1,y1=p['box'];assert b['fixed_box']==p['box']
with Image.open(p['source_path']) as im:assert im.mode=='RGB' and im.size==(3600,3551);pixels=np.asarray(im).copy()
expected=pixels[y0:y1,x0:x1]
with Image.open(b['original_crop']['path']) as im:assert im.mode=='RGB';crop=np.asarray(im).copy()
assert np.array_equal(crop,expected) and sha(b['original_crop']['path'])==b['original_crop']['sha256'];k=p['display_scale'];h,w=crop.shape[:2];repeat=np.empty((h*k,w*k,3),dtype=np.uint8)
for dy in range(k):
    for dx in range(k):repeat[dy::k,dx::k]=crop
r=next(r for r in load('results/E438/v1/mapped_records.json') if r['id']==1);points=[]
for a in r['source_vertices_fraction']:
    values=[]
    for v,offset in zip(a,[x0,y0]):
        raw=Fraction(v)-offset;num=raw.numerator*k;den=raw.denominator;values.append((2*num+den)//(2*den))
    points.append(values)
closed=points+[points[0]];assert b['diagnostic']['closed_display_vertices']==closed;right=Image.fromarray(repeat.copy());ImageDraw.Draw(right).line([tuple(a) for a in closed],fill=tuple(p['line_color']),width=p['line_width']);plot=np.concatenate([repeat,np.asarray(right)],axis=1)
with Image.open(b['diagnostic']['path']) as im:assert im.mode=='RGB' and list(im.size)==[w*k*2,h*k];actual=np.asarray(im).copy()
assert np.array_equal(plot,actual) and sha(b['diagnostic']['path'])==b['diagnostic']['sha256'];assert 'Ran 20 tests' in (o/'fixtures.stderr.txt').read_text(encoding='utf8')
v=load('data/metadata/E445_view_receipts.json');obs=load('data/metadata/E445_visual_observations_v1.json');assert len(v)==2 and [r['path'] for r in v]==[b['original_crop']['path'],b['diagnostic']['path']] and all(r['requested_detail']=='original' and sha(r['path'])==r['sha256'] for r in v);assert obs['same_primed_observer'] and not obs['new_transcription_or_semantic_assignment'];assert obs['coarse_handwriting_vicinity'] in ['SUPPORTED_COARSE_VICINITY','CONTRADICTED','UNKNOWN'] and obs['exact_boundary_to_ink_correspondence'] in ['SUPPORTED','CONTRADICTED','UNKNOWN'];assert obs['physical_glyph_language_or_original_scan_truth']=='UNKNOWN';g=load('logs/storage_resume_2026_10_03/E445_ALIGNMENT_PREPARATION_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events'];assert load('data/metadata/folio_split.json')['f85_f86']['split']=='train';verify_bindings(f['bindings'])
dump(o/'independent_alignment_display_audit.json',dict(status='pass',A1='PASS_20_FIXTURES_SOURCE_CROP_AND_DISPLAY',A2=obs['coarse_handwriting_vicinity'],exact_boundary_correspondence=obs['exact_boundary_to_ink_correspondence'],A3='PASS_EXACT_PIXELS_QUANTIZATION_AND_VIEW_SCOPE',source_crop_size=[w,h],diagnostic_size=[w*k*2,h*k],views=2,shared_Pillow_JPEG_decoder_and_line_renderer_explicit=True,independent_pixel_replication_and_quantization=True,visual_judgment_not_independently_verified=True,physical_glyph_language_original_scan_truth='UNKNOWN'));print(load(o/'independent_alignment_display_audit.json'))
