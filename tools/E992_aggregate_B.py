import gzip,json
def aggregate(path):
 result={k:dict(records=0,span_events=0,distinct_queried_vertices=0,start_mandatory=0,start_optional=0,start_censored=0,end_mandatory=0,end_optional=0,end_censored=0,both_forced=0,one_forced=0,neither_forced=0,span_censored=0,affected_records=0,fully_forced_records=0,necessity_censored_records=0,path_unique_records=0,path_tied_records=0,path_censored_records=0,max_path_count_bits=None)for k in ['unchanged','marked_changed','marked_unchanged']}
 with gzip.open(path,'rb')as stream:
  while True:
   line=stream.readline()
   if not line:break
   row=json.loads(line.decode('ascii'))
   if row['decision']!='accepted':continue
   stats=result[row['original_class']];data=row['calibration']['boundary_necessity'];stats['records']+=1;stats['span_events']+=len(data['span_events']);stats['distinct_queried_vertices']+=len(set(tuple(e[k])for e in data['span_events']for k in ['start','end']))
   if data['all_spans_forced']is False:stats['affected_records']+=1
   elif data['all_spans_forced']is True:stats['fully_forced_records']+=1
   if data['status']!='COMPLETE':stats['necessity_censored_records']+=1
   if data['total_paths']is None:stats['path_censored_records']+=1
   else:
    total=int(data['total_paths']);stats['path_unique_records'if total==1 else'path_tied_records']+=1;bits=total.bit_length()
    if stats['max_path_count_bits']is None or bits>stats['max_path_count_bits']:stats['max_path_count_bits']=bits
   for item in data['span_events']:
    flags=[item['start_mandatory'],item['end_mandatory']]
    for label,flag in zip(['start','end'],flags):
     if flag is None:stats[label+'_censored']+=1
     elif flag is True:stats[label+'_mandatory']+=1
     else:stats[label+'_optional']+=1
    if any(v is None for v in flags):stats['span_censored']+=1
    else:stats[['neither_forced','one_forced','both_forced'][sum(flags)]]+=1
 for stats in result.values():
  for label in ['start','end']:assert sum(stats[label+'_'+suffix]for suffix in ['mandatory','optional','censored'])==stats['span_events']
  assert sum(stats[k]for k in ['both_forced','one_forced','neither_forced','span_censored'])==stats['span_events']
  assert sum(stats[k]for k in ['path_unique_records','path_tied_records','path_censored_records'])==stats['records']
 changed=result['marked_changed']
 if changed['affected_records']>0:prediction=False
 elif changed['span_events']>0 and changed['span_censored']==0:prediction=True
 else:prediction=None
 return result,prediction
