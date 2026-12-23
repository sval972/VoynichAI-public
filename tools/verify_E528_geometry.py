from pathlib import Path
import sys,re,tarfile,json,math
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E528_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E528_output_binding_v1.json')['bindings']);o=Path('results/E528/v1');allowed={r['gate']['source_metadata']['id']:r['gate'] for r in load('results/E527/v2/all_image_metadata_dispositions.json') if r['gate']['status']=='TRAIN_METADATA_CANDIDATE'};member=load('results/E526/v1/schema_prefix_metadata.json')['selected_member']
with tarfile.open('data/raw/E526_annotation_package/project.tar.gz','r:gz') as archive:
 f=archive.extractfile(member)
 with f:raw=f.read(16777217)
assert len(raw)<=16777216;matches=list(re.finditer(rb'^COPY (?:public\.)?digipal_annotation \(([^\r\n]+)\) FROM stdin;\r?\n(.*?)^\\\.\r?$',raw,re.MULTILINE|re.DOTALL));assert len(matches)==1;m=matches[0];names=m.group(1).decode('ascii').split(', ');ix={c:names.index(c) for c in p['columns']}
def decode(field):
 if field==b'\\N':return None
 def sub(match):
  s=match.group(1)
  if re.fullmatch(b'[0-7]{1,3}',s):return bytes([int(s,8)])
  if re.fullmatch(b'x[0-9a-fA-F]{1,2}',s):return bytes([int(s[1:],16)])
  return {b'b':b'\b',b'f':b'\f',b'n':b'\n',b'r':b'\r',b't':b'\t',b'v':b'\v'}.get(s,s)
 return re.sub(rb'\\([0-7]{1,3}|x[0-9a-fA-F]{1,2}|.)',sub,field).decode('utf8')
expected=[];line_number=raw[:m.start(2)].count(b'\n')+1
for line in m.group(2).splitlines(keepends=True):
 fields=line.rstrip(b'\r\n').split(b'\t');assert len(fields)==len(names);identity=decode(fields[ix['image_id']])
 if identity in allowed:expected.append(dict(source_line_ordinal=line_number,fields={c:identity if c=='image_id' else decode(fields[ix[c]]) for c in p['columns']}))
 line_number+=1
assert expected==load(o/'TRAIN_raw_geometry_projection.json')['rows'];saved=load(o/'TRAIN_geometry_readiness.json');assert len(saved)==len(expected);finite=0;refused=0
for source,r in zip(expected,saved):
 fields=source['fields'];image=allowed[fields['image_id']];assert r['source_line_ordinal']==source['source_line_ordinal'] and r['annotation_id']==fields['id'] and r['image_id']==fields['image_id'] and r['image_identity_gate']==image;result=r['result'];why=None
 try:
  obj=json.loads(fields['geo_json']);obj=obj['geometry'] if type(obj) is dict and obj.get('type')=='Feature' else obj
  if type(obj) is not dict or obj.get('type')!='Polygon':raise ValueError('UNSUPPORTED_TYPE')
  rings=obj.get('coordinates')
  if type(rings) is not list or len(rings)!=1:raise ValueError('UNSUPPORTED_RING_COUNT')
  ring=rings[0]
  if type(ring) is not list or len(ring)<4:raise ValueError('RING_SIZE')
  if any(type(point) is not list or len(point)!=2 or any(type(v) not in [int,float] or not math.isfinite(v) for v in point) for point in ring):raise ValueError('NONFINITE_OR_UNSUPPORTED_COORDINATE')
  if ring[0]!=ring[-1]:raise ValueError('OPEN_RING')
  angle=float(fields['rotation'])
  if not math.isfinite(angle):raise ValueError('ROTATION')
  xs=sorted(point[0] for point in ring);ys=sorted(point[1] for point in ring);box=[xs[0],ys[0],xs[-1],ys[-1]]
  if not box[0]<box[2] or not box[1]<box[3]:raise ValueError('DEGENERATE_BOUNDS')
  width=int(image['source_metadata']['width']);height=int(image['source_metadata']['height']);x0,y0,x1,y1=box;ranges=[]
  if x0>=0 and x1<=width and y0>=0 and y1<=height:ranges.append('DECLARED_POSITIVE_XY_RECTANGLE')
  if x0>=0 and x1<=width and y0>=-height and y1<=0:ranges.append('DECLARED_NEGATIVE_Y_RECTANGLE')
  if x0>=0 and x1<=1 and y0>=0 and y1<=1:ranges.append('UNIT_SQUARE_RECTANGLE')
  assert result['status']=='FINITE_CLOSED_RING_CANDIDATE' and result['bbox']==box and result['candidate_ranges']==ranges and result['rotation_numeric']==angle and result['vertices_including_closure']==len(ring);finite+=1
 except (ValueError,TypeError,KeyError,AttributeError) as e:
  assert result['status']=='REFUSED_GEOMETRY';refused+=1
dump(o/'independent_TRAIN_geometry_audit.json',dict(status='pass',TRAIN_rows_checked=len(expected),finite_ring_candidates=finite,refused=refused,selector_before_nonTRAIN_geometry_decoder=True,independent_byte_projection_and_sorted_bounds=True,no_protected_geometry_pixels_or_graph_labels_decoded=True,coordinate_frame_unverified=True))
