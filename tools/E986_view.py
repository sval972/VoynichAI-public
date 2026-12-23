import json
def project(a):
 p=a.get('projection');v=dict(scope='E986',P0=a['P0'],P1=a['P1'],prediction_pass=a['prediction_pass'],metadata=None)
 if p is not None:
  inv=p['inventory'];rows=[];anchors=inv['anchors'][:2]
  for c in inv['candidates'][:12]:rows.append([c['query_literal'],c['source_entry_index'],c['path'],c['mode'],c['type'],c['Git_SHA1'],c['reported_size'],c['ordinary_blob_eligible'],[i for i,x in enumerate(anchors)if x['path']in c['same_object_ID_as_prior_verified_export']]])
  v['metadata']=dict(source_bytes=p['source_bytes'],source_SHA256=p['source_SHA256'],root_tree_SHA1=p['root_tree_SHA1'],entries=p['directory_entry_count'],tree_objects_verified=p['Git_tree_objects_verified'],known_anchors_verified=len(inv['anchors']),query_counts=inv['query_counts'],candidate_columns=['query','source_index','path','mode','type','Git_SHA1','API_size','ordinary_blob','same_prior_export_anchor_indices'],prior_export_legend=[[x['path'],x['Git_blob_SHA1']]for x in anchors],candidate_rows=rows,omitted_candidate_rows=max(0,len(inv['candidates'])-12),all_candidate_metadata_SHA256=inv['all_candidate_metadata_SHA256'],blob_identity_group_count=len(inv['blob_identity_groups']),commit_link_reported_only=True,candidate_payloads_and_input_roles_unverified=True)
 text=json.dumps(v,ensure_ascii=True,separators=(',',':'))+'\n'
 if len(text)>4096:raise ValueError('fixed presentation cap; no shortening allowed')
 return text
