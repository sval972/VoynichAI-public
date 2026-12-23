"""Adjacent original source words, with whitespace-only delimiters and no bridging."""
ALPHABET='abcdefghijklmnopqrstuvwxyz'
def adjacent_source_pairs(paragraph,language):
 if language not in ('LA','EN') or paragraph.get('language')!=language or paragraph.get('usage')!='fit':raise ValueError('named fitting source only')
 spans=paragraph['spans'];out=[]
 for i in range(len(spans)-2):
  previous,delimiter,target=spans[i:i+3]
  if previous.get('kind')!='word' or delimiter.get('kind')!='delimiter' or target.get('kind')!='word':continue
  if not previous.get('eligible') or not target.get('eligible') or previous.get('hyphen_adjacent') or target.get('hyphen_adjacent'):continue
  if not delimiter.get('surface') or not delimiter['surface'].isspace():continue
  if not (delimiter['span_index']==previous['span_index']+1 and target['span_index']==delimiter['span_index']+1 and previous['end']==delimiter['start'] and delimiter['end']==target['start']):raise ValueError('original span continuity required')
  for word in (previous,target):
   if not word.get('target') or set(word['target'])-set(ALPHABET):raise ValueError('unchanged E087 ASCII26 word required')
  out.append(dict(language=language,view=paragraph['view'],group=paragraph['group'],paragraph_id=paragraph['paragraph_id'],paragraph_text_sha256=paragraph['paragraph_text_sha256'],previous_token_id=previous['token_id'],target_token_id=target['token_id'],previous_span_index=previous['span_index'],target_span_index=target['span_index'],previous_start=previous['start'],previous_end=previous['end'],target_start=target['start'],target_end=target['end'],delimiter_surface=delimiter['surface'],previous_surface=previous['surface'],target_surface=target['surface'],previous=previous['target'],target=target['target'],source_usage='fit',normalization='unchanged E087 ASCII26; no E212 canonical23 conversion'))
 return out
