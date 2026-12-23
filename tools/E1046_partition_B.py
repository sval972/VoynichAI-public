def groups(records,partition):
 ordered=[]
 for r in records:
  if r['bits']is not None:ordered.append((r['bits'],r['header'][2]if partition=='PLANE_WRITER'else-1,r['ordinal'],r))
 ordered.sort(key=lambda v:v[:3]);result=[];start=0
 while start<len(ordered):
  end=start+1
  while end<len(ordered)and ordered[end][:2]==ordered[start][:2]:end+=1
  chunk=[v[3]for v in ordered[start:end]];answers=sorted(r['header'][0]for r in chunk);counts=[]
  for answer in answers:
   if not counts or counts[-1][0]!=answer:counts.append([answer,1])
   else:counts[-1][1]+=1
  maximum=0
  for _,n in counts:
   if n>maximum:maximum=n
  predictions=[];has_none=False;correct=0
  for r in chunk:
   if r['prediction']is None:has_none=True
   elif r['prediction']not in predictions:predictions.append(r['prediction'])
   if r['prediction_correct']:correct+=1
  result.append(dict(partition=partition,ordinal=-1,bits=ordered[start][0],writer_label=ordered[start][1]if partition=='PLANE_WRITER'else None,members=sorted(r['ordinal']for r in chunk),size=len(chunk),label_counts=counts,max_count=maximum,max_labels=[a for a,n in counts if n==maximum],ambiguous=len(counts)>1,unavoidable_supported_errors=len(chunk)-maximum,observed_prediction_values=([None]if has_none else[])+sorted(predictions),observed_correct=correct));start=end
 result.sort(key=lambda g:g['members'][0])
 for i,g in enumerate(result):g['ordinal']=i
 return result
def statistics(groups,summary):
 n=ambiguities=affected=maximum=errors=observed=0
 for g in groups:
  n+=g['size'];maximum+=g['max_count'];errors+=g['unavoidable_supported_errors'];observed+=g['observed_correct']
  if len(g['label_counts'])>1:ambiguities+=1;affected+=g['size']
 return dict(supported=n,groups=len(groups),ambiguous_groups=ambiguities,affected_records=affected,oracle_correct_ceiling=maximum,unavoidable_supported_errors=errors,forced_unsupported_errors=summary['records']-n,all_query_ceiling_misses=summary['records']-maximum,ceiling_half_correct_feasible=maximum*2>=summary['records'],original_observed_correct=observed)
