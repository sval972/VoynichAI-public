from collections import Counter
def groups(records,partition):
 buckets={}
 for r in records:
  if r['bits']is not None:buckets.setdefault((r['bits'],r['header'][2]if partition=='PLANE_WRITER'else None),[]).append(r)
 result=[]
 for(bits,writer),members in buckets.items():
  counts=Counter(r['header'][0]for r in members);maximum=max(counts.values());values={r['prediction']for r in members};result.append(dict(partition=partition,ordinal=len(result),bits=bits,writer_label=writer,members=[r['ordinal']for r in members],size=len(members),label_counts=[[k,counts[k]]for k in sorted(counts)],max_count=maximum,max_labels=sorted(k for k,n in counts.items()if n==maximum),ambiguous=len(counts)>1,unavoidable_supported_errors=len(members)-maximum,observed_prediction_values=([None]if None in values else[])+sorted(v for v in values if v is not None),observed_correct=sum(r['prediction_correct']for r in members)))
 return result
def statistics(groups,summary):
 supported=sum(g['size']for g in groups);maximum=sum(g['max_count']for g in groups);return dict(supported=supported,groups=len(groups),ambiguous_groups=sum(g['ambiguous']for g in groups),affected_records=sum(g['size']for g in groups if g['ambiguous']),oracle_correct_ceiling=maximum,unavoidable_supported_errors=supported-maximum,forced_unsupported_errors=summary['unsupported'],all_query_ceiling_misses=summary['records']-maximum,ceiling_half_correct_feasible=2*maximum>=summary['records'],original_observed_correct=sum(g['observed_correct']for g in groups))
