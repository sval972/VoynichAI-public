import gzip,json
from collections import Counter
def aggregate(path):
 names=['records','span_events','distinct_queried_vertices','start_mandatory','start_optional','start_censored','end_mandatory','end_optional','end_censored','both_forced','one_forced','neither_forced','span_censored','affected_records','fully_forced_records','necessity_censored_records','path_unique_records','path_tied_records','path_censored_records']
 counts={k:Counter({n:0 for n in names})for k in ['unchanged','marked_changed','marked_unchanged']};maxbits={k:None for k in counts}
 with gzip.open(path,'rb')as f:
  for raw in f:
   row=json.loads(raw)
   if row['decision']=='excluded':continue
   q=counts[row['original_class']];v=row['calibration']['boundary_necessity'];q['records']+=1;q['span_events']+=v['span_total'];q['distinct_queried_vertices']+=v['distinct_queried_vertices'];q['affected_records']+=int(v['all_spans_forced']is False);q['fully_forced_records']+=int(v['all_spans_forced']is True);q['necessity_censored_records']+=int(v['status']!='COMPLETE')
   total=v['total_paths']
   if total is None:q['path_censored_records']+=1
   else:
    n=int(total);q['path_unique_records'if n==1 else'path_tied_records']+=1;b=n.bit_length();old=maxbits[row['original_class']];maxbits[row['original_class']]=b if old is None else max(old,b)
   for event in v['span_events']:
    a,b=event['start_mandatory'],event['end_mandatory']
    for role,flag in [('start',a),('end',b)]:q[role+('_censored'if flag is None else'_mandatory'if flag else'_optional')]+=1
    if a is None or b is None:q['span_censored']+=1
    elif a and b:q['both_forced']+=1
    elif a or b:q['one_forced']+=1
    else:q['neither_forced']+=1
 result={}
 for name,q in counts.items():
  assert q['start_mandatory']+q['start_optional']+q['start_censored']==q['span_events']==q['end_mandatory']+q['end_optional']+q['end_censored']
  assert q['both_forced']+q['one_forced']+q['neither_forced']+q['span_censored']==q['span_events']
  assert q['path_unique_records']+q['path_tied_records']+q['path_censored_records']==q['records']
  result[name]=dict(q,max_path_count_bits=maxbits[name])
 q=result['marked_changed'];prediction=False if q['affected_records']else True if q['span_events']and not q['span_censored']else None
 return result,prediction
