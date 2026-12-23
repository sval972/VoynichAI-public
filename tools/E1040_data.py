from tools import E1040_io as io
from tools.E1039_container import rows
def records(p,role):
 d=p['inputs'][role];assert io.sha(d['path'])==d['path_SHA256']and io.sha(d['receipt'])==d['receipt_SHA256'];receipt=io.read(d['receipt']);assert receipt['status']=='COMPLETE'and receipt['rows']==p['expected_records']and receipt['decoded_SHA256']==d['decoded_SHA256'];count=0
 for row in rows(d['path'],receipt,p['container_limits']):
  assert type(row)is dict and type(row['ordinal'])is int and row['ordinal']==count and type(row['stroke_count'])is int and 1<=row['stroke_count']<=5 and len(row['strokes'])==row['stroke_count'];groups=[]
  for stroke in row['strokes']:
   assert type(stroke['point_count'])is int and 1<=stroke['point_count']<=100000 and len(stroke['points'])==stroke['point_count'];points=[]
   for point in stroke['points']:
    assert type(point)is list and len(point)==8 and all(type(x)is int and -2147483648<=x<=2147483647 for x in point[:2]);points.append((point[0],point[1]))
   groups.append(points)
  yield row,groups;count+=1
 assert count==p['expected_records']
def preflight_row(row,description):
 import hashlib
 return dict(ordinal=row['ordinal'],source_record_SHA256=hashlib.sha256(io.canonical(row)).hexdigest(),**description)
def empty_preflight():return dict(records=0,groups=0,model_segments=0,model_zero_length_segments=0,singleton_groups=0,logical_pairs=0)
def add_preflight(total,description):
 total['records']+=1;total['groups']+=description['group_count']
 for k in ['model_segments','model_zero_length_segments','singleton_groups','logical_pairs']:total[k]+=description[k]
def empty_geometry():return dict(records=0,multi_group_records=0,reduced_component_records=0,all_groups_disjoint_multi_records=0,intersection_edges=0)
def add_geometry(total,graph):
 total['records']+=1;n=graph['group_count'];c=graph['component_count'];total['multi_group_records']+=n>1;total['reduced_component_records']+=c<n;total['all_groups_disjoint_multi_records']+=n>1 and c==n;total['intersection_edges']+=sum(p['intersects']for p in graph['pairs'])
def projection(preflight,geometry):return dict(preflight=preflight,geometry=geometry,primary=None if geometry is None else geometry['reduced_component_records']>0,secondary=None if geometry is None else geometry['all_groups_disjoint_multi_records']>0,physical_or_native_reference_admission=False)
