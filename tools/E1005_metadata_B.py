import hashlib
from tools import E1005_io as io
from tools.E1005_packet_B import packet
from tools.E1005_tree_frame_B import normalize
from tools.E1005_git_tree_B import verify
def project(paths,owned_expected_tree=None):
 if type(paths)!=list or len(paths)!=1:raise ValueError('source count')
 spec=io.read(io.SOURCE);wanted=spec['requested_tree']
 if owned_expected_tree is not None:
  if not io.local(paths[0]).is_relative_to(io.local(io.BASE+'/qualification')):raise ValueError('override only owned')
  wanted=owned_expected_tree
 if not isinstance(wanted,str)or len(wanted)!=40 or not all(c in '0123456789abcdef'for c in wanted):raise ValueError('expected object format')
 data,frame=packet(paths[0],0);result=None;all_nodes=[];checks=[];root_payload=None;answer=None;candidate=None
 if frame['source_status']=='COMPLETE_ENTITY':
  file=io.local(paths[0]).parent/'entity.bin';body=file.read_bytes();before=hashlib.sha256(body).hexdigest()
  if before!=frame['complete_entity_SHA256']:raise ValueError('original input identity')
  prepared=normalize(body);checks,root_payload=verify(prepared);all_nodes=prepared['all_nodes'];root=[c for c in checks if c['path']==''][0];coherent=not any(not c['matches']for c in checks);same=prepared['root_tree_reported_SHA1']==wanted;answer=same and coherent;by_name={};candidate=answer
  for name in spec['target_basenames']:
   found=[]
   for record in all_nodes:
    if record['path'][record['path'].rfind('/')+1:]==name:
     item=dict(path=record['path'],mode=record['mode'],type=record['type'],reported_SHA1=record['reported_SHA1'],size_present=record['size_present'],reported_size=record['reported_size'],reported_URL=record['reported_URL'],ordinary_blob=record['type']=='blob'and record['mode']in ('100644','100755'));found.append(item)
   if len(found)>spec['target_match_cap']:raise ValueError('whole target list cap')
   ready=False
   if len(found)==1:
    item=found[0];ready=item['ordinary_blob']and item['size_present']and item['reported_size']>0
   if not ready:candidate=False
   by_name[name]=dict(match_count=len(found),matches=found,unique_ordinary_positive_reported_size=ready,file_format_and_contents_verified=False)
  result=dict(expected_root_SHA1=wanted,reported_root_SHA1=prepared['root_tree_reported_SHA1'],root_identity_matches=same,computed_root_SHA1=root['computed_SHA1'],all_directory_IDs_match=coherent,directory_certificates=len(checks),mismatched_directory_count=len([c for c in checks if not c['matches']]),returned_nodes=prepared['returned_nodes'],type_counts=prepared['type_counts'],ordinary_blob_nodes=prepared['ordinary_blob_nodes'],duplicate_SHA1_references=prepared['duplicate_SHA1_references'],all_source_order_nodes_UTF8_SHA256=prepared['all_derived_nodes_UTF8_SHA256'],targets=by_name,reported_sizes_not_cryptographically_bound_by_tree=True,not_blob_bytes_or_availability_or_format_verification=True)
  if io.sha(file.relative_to(io.R))!=before:raise ValueError('source input not stable')
 return dict(source_frames=[frame],inventory=result,prediction_pass=answer,background_candidate_condition=candidate,no_blob_archive_image_stroke_or_native_admission=True,UTF8_and_Git_mode_interpretation_conditional=True),all_nodes,checks,root_payload
