import json
def render(a):
 out={k:a.get(k)for k in ['P0','P1','prediction_pass','process','all_owned_children_ended','local_derived_metadata_only_no_HTML_reparse_network_paper_or_native']};x=a.get('analysis')
 if x is None:out['analysis']=None
 else:
  def claim(c):
   if c is None:return None
   return {k:c[k]for k in ['block_index','context_heading_index','context_text','context_complete','has_methods_context','anchor_complete','eligible','reason','public_static_URL_for_display']}
  out['analysis']=dict(source_entity_SHA256=x['source_entity_SHA256'],source_identity_block_indices=x['source_identity_block_indices'],
   named_claim_count=len(x['named_anchor_claims']),methods_context_candidate_count=len(x['methods_context_candidates']),
   claims=[claim(c)for c in x['named_anchor_claims'][:4]],first_context_candidate=claim(x['first_context_candidate']),
   selected_named_pointer=claim(x['selected_named_pointer']),ambiguous_context_targets=x['ambiguous_context_targets'],
   source_order_context_not_visual_DOM_or_verified_annotations=True,other_source_blocks='NOT_HUMAN_DISPLAYED_NO_PAPER_OR_ASSET_OPEN')
  for key in ['claims','first_context_candidate','selected_named_pointer']:
   if len(json.dumps(out['analysis'][key],ensure_ascii=True))>3000:out['analysis'][key]='WHOLE_FIELD_OMITTED_RENDER_LIMIT'
 text=json.dumps(out,ensure_ascii=True,indent=2)+'\n'
 if len(text)>8000:raise ValueError('original summary cap/no shortening')
 return text
