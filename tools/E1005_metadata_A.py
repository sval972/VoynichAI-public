import hashlib
from tools import E1005_io as io
from tools.E1005_packet_A import packet
from tools.E1005_tree_frame_A import normalize
from tools.E1005_git_tree_A import verify
def project(paths,owned_expected_tree=None):
 if type(paths)is not list or len(paths)!=1:raise ValueError('single tree source')
 s=io.read(io.SOURCE);expected=s['requested_tree']
 if owned_expected_tree is not None:
  if not io.local(paths[0]).is_relative_to(io.local(io.BASE+'/qualification')):raise ValueError('owned override scope')
  expected=owned_expected_tree
 if type(expected)is not str or len(expected)!=40 or any(c not in '0123456789abcdef'for c in expected):raise ValueError('expected tree identity')
 value,source=packet(paths[0],0);inventory=None;nodes=[];certificates=[];payload=None;primary=secondary=None
 if source['source_status']=='COMPLETE_ENTITY':
  path=(io.local(paths[0]).parent/'entity.bin').relative_to(io.R).as_posix();raw=io.local(path).read_bytes()
  if hashlib.sha256(raw).hexdigest()!=source['complete_entity_SHA256']:raise ValueError('source bytes changed')
  f=normalize(raw);certificates,payload=verify(f);nodes=f['all_nodes'];root=next(r for r in certificates if r['path']=='');all_match=all(r['matches']for r in certificates);identity=f['root_tree_reported_SHA1']==expected;primary=identity and all_match;targets={};secondary=primary
  for name in s['target_basenames']:
   matches=[]
   for row in nodes:
    if row['path'].rsplit('/',1)[-1]!=name:continue
    d={k:row[k]for k in ['path','mode','type','reported_SHA1','size_present','reported_size','reported_URL']};d['ordinary_blob']=row['type']=='blob'and row['mode']in ['100644','100755'];matches.append(d)
   if len(matches)>s['target_match_cap']:raise ValueError('target metadata cap')
   ready=len(matches)==1 and matches[0]['ordinary_blob']and matches[0]['size_present']and matches[0]['reported_size']>0;secondary=secondary and ready;targets[name]=dict(match_count=len(matches),matches=matches,unique_ordinary_positive_reported_size=ready,file_format_and_contents_verified=False)
  inventory=dict(expected_root_SHA1=expected,reported_root_SHA1=f['root_tree_reported_SHA1'],root_identity_matches=identity,computed_root_SHA1=root['computed_SHA1'],all_directory_IDs_match=all_match,directory_certificates=len(certificates),mismatched_directory_count=sum(not r['matches']for r in certificates),returned_nodes=f['returned_nodes'],type_counts=f['type_counts'],ordinary_blob_nodes=f['ordinary_blob_nodes'],duplicate_SHA1_references=f['duplicate_SHA1_references'],all_source_order_nodes_UTF8_SHA256=f['all_derived_nodes_UTF8_SHA256'],targets=targets,reported_sizes_not_cryptographically_bound_by_tree=True,not_blob_bytes_or_availability_or_format_verification=True)
  if io.sha(path)!=source['complete_entity_SHA256']:raise ValueError('source changed during computation')
 p=dict(source_frames=[source],inventory=inventory,prediction_pass=primary,background_candidate_condition=secondary,no_blob_archive_image_stroke_or_native_admission=True,UTF8_and_Git_mode_interpretation_conditional=True)
 return p,nodes,certificates,payload
