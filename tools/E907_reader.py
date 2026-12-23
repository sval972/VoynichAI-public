import json
def render(a):
 x={k:a.get(k)for k in ['P0','P1','prediction_pass','gates','all_owned_children_ended',
  'no_book_image_model_or_native_admission','no_asset_content_interpreted_or_viewed','derivative_PDF_and_original_XML_lineage_preserved','metadata']}
 text=json.dumps(x,ensure_ascii=True,indent=2)+'\n'
 if len(text)>12000:raise ValueError('original operational projection cap; no shortening/rerender')
 return text
