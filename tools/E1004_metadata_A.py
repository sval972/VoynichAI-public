import re
from tools import E1004_io as io
from tools.E1004_packet_A import packet
def project(paths):
 if type(paths)is not list or len(paths)!=1:raise ValueError('one packet')
 value,frame=packet(paths[0],0);s=io.read(io.SOURCE);commit=tree=None;result=None
 if frame['source_status']=='COMPLETE_ENTITY':
  if type(value)is not dict or type(value.get('tree'))is not dict:raise ValueError('commit/tree objects')
  def text(v,cap):
   if type(v)is not str or not 1<=len(v)<=cap:raise ValueError('metadata text')
   return v
  h=text(value['sha'],128);url=text(value['url'],1024);t=text(value['tree']['sha'],128);tu=text(value['tree']['url'],1024)
  commit=dict(reported_SHA1=h,lowercase_40hex_SHA1=re.fullmatch('[0-9a-f]{40}',h)is not None,matches_requested_SHA1=h==s['requested_commit'],reported_URL=url,exact_commit_URL_matches=url==s['urls'][0])
  tree=dict(reported_SHA1=t,lowercase_40hex_SHA1=re.fullmatch('[0-9a-f]{40}',t)is not None,reported_URL=tu,same_repository_tree_URL_matches=tu==s['git_prefix']+'trees/'+t)
  result=all([commit['lowercase_40hex_SHA1'],commit['matches_requested_SHA1'],commit['exact_commit_URL_matches'],tree['lowercase_40hex_SHA1'],tree['same_repository_tree_URL_matches']])
 return dict(source_frames=[frame],commit_identity=commit,tree_reference=tree,prediction_pass=result,provider_metadata_only_not_raw_Git_object_verification=True,no_tree_blob_author_date_signature_or_E1002_pin=True)
