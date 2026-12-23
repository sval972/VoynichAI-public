from collections import defaultdict,Counter
ROOTS=['images_background','strokes_background'];EXT=['.png','.txt']
def classify(x):
 n=x['slot'];v=x['member'];parts=v['name'].split('/');reasons=[]
 if v['directory_by_name']or v['directory_by_attr']:reasons.append('DIRECTORY')
 if not v['safe_relative_path']:reasons.append('UNSAFE_PATH')
 if v['reported_symlink']:reasons.append('SYMLINK')
 if v['reported_special_file']:reasons.append('SPECIAL_FILE')
 if not v['compression_supported']:reasons.append('UNSUPPORTED_METHOD')
 if v['UnicodePath_extra_present']:reasons.append('UNICODE_PATH_EXTRA')
 grammar=len(parts)==4 and parts[0]==ROOTS[n]and all(parts)and parts[-1].endswith(EXT[n])and len(parts[-1])>len(EXT[n])
 if not grammar:reasons.append('LITERAL_SCHEMA')
 kind='candidate'if not reasons else'directory'if v['directory_by_name']or v['directory_by_attr']else'other'
 key=[parts[1],parts[2],parts[3][:-len(EXT[n])]]if kind=='candidate'else None
 return dict(record_type='classification',slot=n,index=v['index'],kind=kind,reasons=reasons,key=key)
def analyze(rows):
 ledger=[];maps=[defaultdict(list),defaultdict(list)];counts=[Counter(),Counter()];reasons=[Counter(),Counter()];input_counts=[0,0]
 for row in rows:
  c=classify(row);ledger.append(c);n=c['slot'];input_counts[n]+=1;counts[n][c['kind']]+=1;reasons[n].update(c['reasons'])
  if c['kind']=='candidate':maps[n][tuple(c['key'])].append(c['index'])
 keys=sorted(set(maps[0])|set(maps[1]),key=lambda k:tuple(v.encode('utf8')for v in k));groups=defaultdict(list);paired=unmatched=0;dup=[0,0]
 for key in keys:
  images=maps[0].get(key,[]);strokes=maps[1].get(key,[]);unique=len(images)==len(strokes)==1;paired+=unique;unmatched+=not images or not strokes
  for n,v in enumerate([images,strokes]):dup[n]+=len(v)>1
  p=dict(record_type='pair',key=list(key),image_indices=images,stroke_indices=strokes,unique_pair=unique);ledger.append(p);groups[key[:2]].append(p)
 group_rows=[]
 for key in sorted(groups,key=lambda k:tuple(v.encode('utf8')for v in k)):
  entries=groups[key];g=dict(record_type='group',key=list(key),union_keys=len(entries),image_candidates=sum(len(v['image_indices'])for v in entries),stroke_candidates=sum(len(v['stroke_indices'])for v in entries),unique_pairs=sum(v['unique_pair']for v in entries));group_rows.append(g);ledger.append(g)
 primary=bool(keys)and paired==len(keys);alphabets=sorted({k[0]for k in keys},key=lambda s:s.encode('utf8'));secondary=primary and len(alphabets)==30 and all(g['union_keys']==g['image_candidates']==g['stroke_candidates']==g['unique_pairs']==20 for g in group_rows);hist=Counter(g['unique_pairs']for g in group_rows)
 projection=dict(input_rows_by_slot=input_counts,classification_counts_by_slot=[{k:counts[n][k]for k in ['candidate','directory','other']}for n in range(2)],reason_counts_by_slot=[dict(sorted(v.items()))for v in reasons],union_candidate_keys=len(keys),one_to_one_pairs=paired,unmatched_keys=unmatched,duplicate_candidate_keys_by_slot=dup,candidate_alphabet_labels=alphabets,candidate_alphabet_count=len(alphabets),character_group_count=len(group_rows),groups_by_unique_pair_count=[[k,hist[k]]for k in sorted(hist)],prediction_pass=primary,secondary_prediction_pass=secondary,output_row_counts=dict(classification=len(rows),pair=len(keys),group=len(group_rows)),filename_metadata_only_not_writer_or_payload_truth=True)
 return projection,ledger
