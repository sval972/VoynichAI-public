"""Consecutive original token references, never missing-token/locus bridging."""
def adjacent_native_pairs(records,views,groups):
 records=tuple(records);index={};ids=set()
 for j,r in enumerate(records):
  row=r['original_reference']['input_row'];g=r['group'];i=row['token_index'];word=row['token']
  if r['view'] not in views or g not in groups or row['folio_group']!=g:raise ValueError('registered witness/group required')
  if isinstance(i,bool) or not isinstance(i,int) or i<0:raise ValueError('nonnegative original token index required')
  if not word or len(word)>4096 or any(c not in 'abcdefghijklmnopqrstuvwxyz' for c in word):raise ValueError('unchanged strict ASCII26 token required')
  if not row['page'] or not row['locus_id']:raise ValueError('original page and locus required')
  key=(r['view'],g,row['page'],row['locus_id'],i)
  if key in index or r['E263_prediction_index'] in ids:raise ValueError('unique original reference required')
  index[key]=(j,r);ids.add(r['E263_prediction_index'])
 pairs=[]
 for j,r in enumerate(records):
  row=r['original_reference']['input_row'];key=(r['view'],r['group'],row['page'],row['locus_id'],row['token_index']+1)
  if key not in index:continue
  k,t=index[key];tr=t['original_reference']['input_row']
  pairs.append(dict(view=r['view'],group=r['group'],page=row['page'],locus_id=row['locus_id'],previous_token_index=row['token_index'],target_token_index=tr['token_index'],previous_selected_index=j,target_selected_index=k,previous_reference=r,target_reference=t,previous=row['token'],target=tr['token']))
 return pairs
