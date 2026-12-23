from pathlib import Path
import sys,json,ast,math,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E528_preregistration_v2.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E528_output_binding_v2.json')['bindings']);o=Path('results/E528/v2');source=load('results/E528/v1/TRAIN_raw_geometry_projection.json')['rows'];saved=load(o/'TRAIN_serialization_and_geometry_readiness.json');assert len(source)==len(saved)==640;finite=0;refused=0
for original,row in zip(source,saved):
 fields=original['fields'];raw=fields['geo_json'];assert row['source_line_ordinal']==original['source_line_ordinal'] and row['annotation_id']==fields['id'] and row['image_id']==fields['image_id'] and row['raw_geometry_UTF8_sha256']==hashlib.sha256(raw.encode('utf8')).hexdigest();gate=row['image_identity_gate'];assert gate['status']=='TRAIN_METADATA_CANDIDATE' and gate['source_metadata']['id']==fields['image_id'];result=row['result']
 try:obj=json.loads(raw);kind='STRICT_JSON'
 except json.JSONDecodeError:obj=ast.literal_eval(raw);kind='BOUNDED_PYTHON_LITERAL'
 if result['status']=='REFUSED_SERIALIZATION':refused+=1;continue
 view=result['serialization_view'];canonical=view['canonical_JSON'];assert view['kind']==kind and json.loads(canonical)==obj and view['canonical_UTF8_sha256']==hashlib.sha256(canonical.encode('utf8')).hexdigest();shape=obj['geometry'] if obj.get('type')=='Feature' else obj;assert shape['type']=='Polygon' and len(shape['coordinates'])==1;ring=shape['coordinates'][0];assert len(ring)>=4 and ring[0]==ring[-1] and all(type(point) is list and len(point)==2 and all(type(v) in [int,float] and math.isfinite(v) for v in point) for point in ring);xs=sorted(point[0] for point in ring);ys=sorted(point[1] for point in ring);bbox=[xs[0],ys[0],xs[-1],ys[-1]];x0,y0,x1,y1=bbox;assert x0<x1 and y0<y1;angle=float(fields['rotation']);assert math.isfinite(angle);m=gate['source_metadata'];width=int(m['width']);height=int(m['height']);flags=[]
 if x0>=0 and x1<=width and y0>=0 and y1<=height:flags.append('DECLARED_POSITIVE_XY_RECTANGLE')
 if x0>=0 and x1<=width and y0>=-height and y1<=0:flags.append('DECLARED_NEGATIVE_Y_RECTANGLE')
 if x0>=0 and x1<=1 and y0>=0 and y1<=1:flags.append('UNIT_SQUARE_RECTANGLE')
 assert result['status']=='FINITE_CLOSED_RING_CANDIDATE' and result['bbox']==bbox and result['candidate_ranges']==flags and result['rotation_numeric']==angle and result['vertices_including_closure']==len(ring);finite+=1
dump(o/'independent_literal_geometry_audit.json',dict(status='pass',TRAIN_rows_checked=640,finite_ring_candidates=finite,refused_serializations=refused,shared_JSON_AST_primitives_disclosed=True,independent_canonical_value_and_sorted_range_arithmetic=True,v1_refusals_unchanged=True,coordinate_frame_unverified=True,no_new_SQL_or_protected_geometry_or_pixels=True))
