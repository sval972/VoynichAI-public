def classify(x):
 slot=x['slot'];m=x['member'];r=[];directory=m['directory_by_name']or m['directory_by_attr']
 for name,yes in [('DIRECTORY',directory),('UNSAFE_PATH',not m['safe_relative_path']),('SYMLINK',m['reported_symlink']),('SPECIAL_FILE',m['reported_special_file']),('UNSUPPORTED_METHOD',not m['compression_supported']),('UNICODE_PATH_EXTRA',m['UnicodePath_extra_present'])]:
  if yes:r.append(name)
 parts=m['name'].split('/');suffix=('.png','.txt')[slot];root=('images_background','strokes_background')[slot];valid=len(parts)==4
 if valid:valid=parts[0]==root and all(p!=''for p in parts)and parts[3][-len(suffix):]==suffix and len(parts[3])>len(suffix)
 if not valid:r.append('LITERAL_SCHEMA')
 if not r:kind='candidate';key=[parts[1],parts[2],parts[3][:len(parts[3])-len(suffix)]]
 elif directory:kind='directory';key=None
 else:kind='other';key=None
 return dict(record_type='classification',slot=slot,index=m['index'],kind=kind,reasons=r,key=key)
def analyze(rows):
 ledger=[];triples=[];counts=[dict(candidate=0,directory=0,other=0),dict(candidate=0,directory=0,other=0)];why=[{},{}];input_counts=[0,0]
 for x in rows:
  v=classify(x);ledger.append(v);s=v['slot'];input_counts[s]+=1;counts[s][v['kind']]+=1
  for reason in v['reasons']:why[s][reason]=why[s].get(reason,0)+1
  if v['key']is not None:triples.append((tuple(v['key']),s,v['index']))
 triples.sort(key=lambda t:(tuple(s.encode('utf8')for s in t[0]),t[1],t[2]));i=0;pairs=[];dup=[0,0];paired=unmatched=0
 while i<len(triples):
  key=triples[i][0];j=i;indices=[[],[]]
  while j<len(triples)and triples[j][0]==key:indices[triples[j][1]].append(triples[j][2]);j+=1
  unique=len(indices[0])==1 and len(indices[1])==1
  if unique:paired+=1
  if not indices[0]or not indices[1]:unmatched+=1
  for s in [0,1]:
   if len(indices[s])>1:dup[s]+=1
  p=dict(record_type='pair',key=list(key),image_indices=indices[0],stroke_indices=indices[1],unique_pair=unique);ledger.append(p);pairs.append(p);i=j
 groups=[];i=0
 while i<len(pairs):
  key=pairs[i]['key'][:2];j=i;ci=cs=cp=0
  while j<len(pairs)and pairs[j]['key'][:2]==key:
   ci+=len(pairs[j]['image_indices']);cs+=len(pairs[j]['stroke_indices']);cp+=int(pairs[j]['unique_pair']);j+=1
  g=dict(record_type='group',key=key,union_keys=j-i,image_candidates=ci,stroke_candidates=cs,unique_pairs=cp);groups.append(g);ledger.append(g);i=j
 alphabets=[]
 for p in pairs:
  a=p['key'][0]
  if not alphabets or alphabets[-1]!=a:alphabets.append(a)
 primary=len(pairs)>0 and paired==len(pairs);secondary=primary and len(alphabets)==30;hist={}
 for g in groups:
  if any(g[k]!=20 for k in ['union_keys','image_candidates','stroke_candidates','unique_pairs']):secondary=False
  n=g['unique_pairs'];hist[n]=hist.get(n,0)+1
 return dict(input_rows_by_slot=input_counts,classification_counts_by_slot=counts,reason_counts_by_slot=[dict(sorted(v.items()))for v in why],union_candidate_keys=len(pairs),one_to_one_pairs=paired,unmatched_keys=unmatched,duplicate_candidate_keys_by_slot=dup,candidate_alphabet_labels=alphabets,candidate_alphabet_count=len(alphabets),character_group_count=len(groups),groups_by_unique_pair_count=[[k,hist[k]]for k in sorted(hist)],prediction_pass=primary,secondary_prediction_pass=secondary,output_row_counts=dict(classification=len(rows),pair=len(pairs),group=len(groups)),filename_metadata_only_not_writer_or_payload_truth=True),ledger
