import json
def render(a):
 out={k:a.get(k)for k in ['P0','P1','prediction_pass','retained_entity_bytes','gates','all_owned_children_ended','scope']};m=a.get('metadata')
 if m is None:out['metadata']=None
 else:
  rows=m['blocks'];claims=m['named_anchor_claims']
  def claim(c):
   if c is None:return None
   return dict(block_index=c['block_index'],text=rows[c['block_index']]['text'],
    context_heading_index=c['context_heading_index'],context_text=c['context_text'],context_complete=c['context_complete'],
    has_download_context=c['has_download_context'],anchor_complete=c['anchor_complete'],eligible=c['eligible'],reason=c['reason'],
    literal_href=c['raw_href']if c['public_static_URL_for_display']is not None else'WHOLE_HREF_OMITTED_UNSAFE_OR_UNRESOLVED',
    derived_resolved_URL=c['public_static_URL_for_display'])
  out['metadata']=dict(identity_count=len(m['identity_block_indices']),identity=[rows[n]['text']for n in m['identity_block_indices'][:8]],
   named_anchor_claim_count=len(claims),download_context_candidate_count=len(m['download_context_candidates']),
   named_claims=[claim(c)for c in claims[:4]],first_context_candidate=claim(m['first_context_candidate']),
   selected_named_pointer=claim(m['selected_named_pointer']),ambiguous_context_targets=m['ambiguous_context_targets'],
   annotation_claim_count=sum(x['eligible']for x in m['annotation_candidates']),
   secondary_annotation_claims=[rows[x['block_index']]['text']for x in m['annotation_candidates']if x['eligible']][:4],
   secondary_generic_keyword_prediction_ignored=m['secondary_generic_prediction_ignored'],
   source_order_context_not_visual_DOM_or_annotation_truth=True,
   other_HTML_blocks_and_incidental_examples='RAW_AND_MACHINE_LEDGERS_RETAINED_NOT_DISPLAYED')
  for key in ['identity','named_claims','first_context_candidate','selected_named_pointer','secondary_annotation_claims']:
   if len(json.dumps(out['metadata'][key],ensure_ascii=True))>4000:out['metadata'][key]='WHOLE_FIELD_OMITTED_RENDER_LIMIT'
 text=json.dumps(out,ensure_ascii=True,indent=2)+'\n'
 if len(text)>12000:raise ValueError('original summary cap, no shorter rerender')
 return text
