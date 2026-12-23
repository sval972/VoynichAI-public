from tools import E1004_io as io
from tools.E1004_packet_B import packet
def project(paths):
 if type(paths)!=list or len(paths)!=1:raise ValueError('single source slot')
 obj,source=packet(paths[0],0);spec=io.read(io.SOURCE);c=None;t=None;answer=None
 if source['source_status']=='COMPLETE_ENTITY':
  if not isinstance(obj,dict)or not isinstance(obj.get('tree'),dict):raise ValueError('commit schema')
  fields=[]
  for v,limit in [(obj['sha'],128),(obj['url'],1024),(obj['tree']['sha'],128),(obj['tree']['url'],1024)]:
   if type(v)!=str or len(v)==0 or len(v)>limit:raise ValueError('strict bounded field')
   fields.append(v)
  identifier,link,tree_id,tree_link=fields
  def hash40(v):return len(v)==40 and all(ch in '0123456789abcdef'for ch in v)
  c=dict(reported_SHA1=identifier,lowercase_40hex_SHA1=hash40(identifier),matches_requested_SHA1=identifier==spec['requested_commit'],reported_URL=link,exact_commit_URL_matches=link==spec['urls'][0]);t=dict(reported_SHA1=tree_id,lowercase_40hex_SHA1=hash40(tree_id),reported_URL=tree_link,same_repository_tree_URL_matches=tree_link==spec['git_prefix']+'trees/'+tree_id)
  answer=c['lowercase_40hex_SHA1']and c['matches_requested_SHA1']and c['exact_commit_URL_matches']and t['lowercase_40hex_SHA1']and t['same_repository_tree_URL_matches']
 return dict(source_frames=[source],commit_identity=c,tree_reference=t,prediction_pass=answer,provider_metadata_only_not_raw_Git_object_verification=True,no_tree_blob_author_date_signature_or_E1002_pin=True)
