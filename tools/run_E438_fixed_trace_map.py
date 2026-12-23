from pathlib import Path
from datetime import datetime,timezone
from fractions import Fraction
import sys,json,subprocess,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.imaging.annotation_frame_map import selected_transform,map_polygon,inverse,exact_number
from src.imaging.annotation_geometry import contained,display_box
from tools.E435_region_geometry import envelope
p=load('data/metadata/E438_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E438/v1');o.mkdir(parents=True,exist_ok=False);start=time.monotonic()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_annotation_frame_map','tests.test_annotation_geometry'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 23 tests' in q.stderr
raw=Path('data/raw/E437_tracing_metadata/rosettes');t=selected_transform((raw/'poly_transforms_f85v_86r.csv').read_text(encoding='utf8'),1);d=json.loads((raw/'gallows/f85v_86r_P1.json').read_text(encoding='utf8'),parse_float=Fraction);source=json.loads(Path('data/raw/E436_TRAIN_frame/polygons.json').read_text(encoding='utf8'),parse_float=Fraction);region=next(r for r in source['polygons'] if type(r.get('id')) is int and r['id']==1);rb=envelope(region);size=p['image_size'];trace_size=d.get('imageWH');assert type(d['paraNum']) is int and d['paraNum']==1;assert type(trace_size) is list and len(trace_size)==2 and all(type(v) is int and v>0 for v in trace_size);assert len(d['gallows'])==19;ids=[r.get('id') for r in d['gallows']];assert all(type(v) is int for v in ids) and len(set(ids))==len(ids)
records=[]
for i,g in enumerate(d['gallows']):
    try:
        points,box=map_polygon(g['polygon'],t);rawpoints=[tuple(exact_number(v) for v in q) for q in g['polygon']];rawbox=(min(v[0] for v in rawpoints),min(v[1] for v in rawpoints),max(v[0] for v in rawpoints),max(v[1] for v in rawpoints));assert all(inverse(a,t)==b for a,b in zip(points,rawpoints))
        records.append(dict(source_index=i,id=g['id'],status='pass_geometry',source_vertices_fraction=[[str(v) for v in q] for q in rawpoints],mapped_vertices_fraction=[[str(v) for v in q] for q in points],raw_envelope_fraction=[str(v) for v in rawbox],mapped_envelope_fraction=[str(v) for v in box],raw_trace_envelope_contained=contained(rawbox,trace_size),mapped_image_envelope_contained=contained(box,size),mapped_region_envelope_contained=bool(rb[0]<=box[0]<box[2]<=rb[2] and rb[1]<=box[1]<box[3]<=rb[3]),exact_roundtrip=True,**display_box(box,size)))
    except (ValueError,KeyError,TypeError) as e:records.append(dict(source_index=i,id=g['id'],status='invalid_geometry',error=dict(type=type(e).__name__,message=str(e))))
selected=min(ids);g=next(r for r in records if r['id']==selected);plan=None
if g['status']=='pass_geometry':
    b=list(map(Fraction,g['mapped_envelope_fraction']));expanded=[b[0]-39,b[1]-39,b[2]+39,b[3]+39];plan=dict(selected_id=selected,source_index=g['source_index'],margin=39,expanded_fraction=[str(v) for v in expanded],**display_box(expanded,size))
gate=trace_size[0]==3600 and all(r['status']=='pass_geometry' and r['mapped_image_envelope_contained'] for r in records)
dump(o/'mapped_records.json',records);dump(o/'fixed_future_view_plan.json',dict(frozen_before_any_subsequent_crop_view_utc=datetime.now(timezone.utc).isoformat(),selection='smallest_integer_gallow_id_no_class_selection',plan=plan,no_view_performed=True,raw_image_sha256=p['bindings']['data/raw/E436_TRAIN_frame/raw_candidate.jpg']))
dump(o/'summary.json',dict(status='pass_mechanical_mapping',Q1='PASS_23_FIXTURES',Q2='PASS_DECLARED_FRAME_AND_IMAGE_ENVELOPES' if gate else 'FAIL_OR_UNKNOWN',mapping_equation='folio = origin + offset + crop / scale',selected_numeric_transform={k:str(v) if type(v) is Fraction else v for k,v in t.items()},declared_trace_image_size=trace_size,expected_crop_width=3600,mapped_candidate_records=len(records),mapped_vertices=sum(len(r.get('mapped_vertices_fraction',[])) for r in records),invalid_records=sum(r['status']!='pass_geometry' for r in records),raw_trace_envelopes_contained=sum(r.get('raw_trace_envelope_contained',False) for r in records),mapped_image_envelopes_contained=sum(r.get('mapped_image_envelope_contained',False) for r in records),mapped_region_envelopes_contained=sum(r.get('mapped_region_envelope_contained',False) for r in records),selected_id=selected,body_seconds=time.monotonic()-start,physical_trace_alignment_glyph_or_language_truth='UNKNOWN',no_images_decoded_or_viewed=True,no_transcription_attribute_or_role_values_emitted=True))
print(load(o/'summary.json'))
