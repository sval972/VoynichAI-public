import json
def render(a):
 out={k:a.get(k)for k in ['P0','P1','prediction_pass','retained_entity_bytes','gates','all_owned_children_ended','scope']}
 m=a.get('metadata')
 if m is not None:
  blocks=m['blocks'];out['metadata']=dict(identity=[blocks[i]['text']for i in m['identity_block_indices'][:8]],
   identity_count=len(m['identity_block_indices']),annotation_count=sum(x['eligible']for x in m['annotation_candidates']),
   release_count=sum(x['eligible']for x in m['release_candidates']),
   annotation_claims=[blocks[x['block_index']]['text']for x in m['annotation_candidates']if x['eligible']][:4],
   release_leads=[dict(text=blocks[x['block_index']]['text'],URL=x['resolved_URL']if len(x['resolved_URL'])<=512 else'WHOLE_URL_OMITTED_OVER512')for x in m['release_candidates']if x['eligible']][:4],
   source_statements_not_verified_masks_or_official_independent_provenance=True,
   all_other_blocks_and_incidental_examples='RAW_AND_MACHINE_LEDGER_RETAINED_NOT_DISPLAYED')
 else:out['metadata']=None
 for k in ['identity','annotation_claims','release_leads']:
  if m is not None and len(json.dumps(out['metadata'][k],ensure_ascii=True))>4000:out['metadata'][k]='WHOLE_FIELD_OMITTED_RENDER_LIMIT'
 text=json.dumps(out,ensure_ascii=True,indent=2)+'\n'
 if len(text)>12000:raise ValueError('original summary cap, no shortening/rerender')
 return text
