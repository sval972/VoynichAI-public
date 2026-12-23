import hashlib
from collections import Counter
from tools.E993_contract import pins,frame
from tools.E991_contract import unchanged
from tools.E991_input_A import Reader
from tools.E991_control_A import validate
from tools.E993_bounds_A import analyse,prediction
from tools.E991_ledger_io import Writer,canonical
def digest(s):return hashlib.sha256(s.encode()).hexdigest()
def inspect_problem(spec,diagnostic):
 from tools import E993_io as io
 before=pins(spec);s=spec['base_source_spec'];ref=spec['reference_ledgers']['producer'];streams=[Reader(v,s['decoded_stream_cap'],s['JSONL_line_cap'],s['record_cap'])for v in s['sources']+[ref]];iterators=list(map(iter,streams));end=object();seen=set();classes=Counter();rows=accepted=excluded=spans=0
 names=['records','complete','censored','length_sufficient','histogram_only_sufficient','not_certified','length_lower_sum','count_lower_sum','reference_global_sum','reference_span_sum','order_gap_sum','order_positive_records','original_compatible','original_incompatible'];summary={k:dict(**{n:0 for n in names},max_order_gap=None)for k in ['unchanged','marked_changed','marked_unchanged']}
 stem=diagnostic.removesuffix('_diagnostics.json');writer=Writer(io.local(stem+'_ledger.jsonl.gz'),spec['ledger_cap'])
 try:
  while True:
   r,p,old=[next(it,end)for it in iterators]
   if all(v is end for v in [r,p,old]):break
   if any(v is end for v in [r,p,old]):raise ValueError('three stream frame')
   validate(r,p,s)
   if r['record_id']in seen:raise ValueError('duplicate ID')
   seen.add(r['record_id']);prefix=dict(ordinal=rows,record_id_SHA256=digest(r['record_id']),source_path_SHA256=digest(r['source_path']),source_byte_start=r['byte_start'],source_byte_end=r['byte_end'],decision=r['status'],original_class=r.get('class'),reason_SHA256=None if r['reason']is None else digest(r['reason']),source_flags_SHA256=hashlib.sha256(canonical(r['source_flags'])).hexdigest())
   if type(old)is not dict or set(old)!=set(prefix)|{'calibration','reading_hashes'}or any(old[k]!=v for k,v in prefix.items())or any(type(old[k])is not int for k in ['ordinal','source_byte_start','source_byte_end']):raise ValueError('old numeric row correspondence')
   row=dict(**prefix,reference_numeric_row_SHA256=hashlib.sha256(canonical(old)).hexdigest(),reading_hashes=old['reading_hashes'],count_certificate=None);rows+=1
   if r['status']=='excluded':
    if old['calibration']is not None or old['reading_hashes']is not None:raise ValueError('excluded numeric frame')
    excluded+=1
   else:
    accepted+=1;kind=r['class'];classes[kind]+=1;spans+=len(r['spans'])
    if old['reading_hashes']!={k:digest(r[k])for k in ['facs','dipl']}:raise ValueError('old reading hashes')
    for role in ['facs','dipl']:
     rebuilt=''.join(r['outside_chunks'][i]+span[role]['text']for i,span in enumerate(r['spans']))+r['outside_chunks'][-1]
     if rebuilt!=r[role]:raise ValueError('complete annotation reconstruction')
    v=analyse(r['facs'],r['dipl'],old['calibration']);row['count_certificate']=v;q=summary[kind];q['records']+=1;q['complete'if v['cost_complete']else'censored']+=1;q['length_lower_sum']+=v['length_lower'];q['count_lower_sum']+=v['count_lower']
    if v['reference_global_cost']is not None:q['reference_global_sum']+=v['reference_global_cost'];q['order_gap_sum']+=v['order_gap'];q['order_positive_records']+=int(v['order_gap']>0);q['max_order_gap']=v['order_gap']if q['max_order_gap']is None else max(q['max_order_gap'],v['order_gap'])
    if v['reference_span_cost']is not None:q['reference_span_sum']+=v['reference_span_cost']
    if v['cost_complete']:
     q['original_compatible'if v['reference_compatible']else'original_incompatible']+=1;q[{'LENGTH_SUFFICIENT':'length_sufficient','HISTOGRAM_ONLY_SUFFICIENT':'histogram_only_sufficient','NOT_CERTIFIED_BY_THESE_TWO_BOUNDS':'not_certified'}[v['certificate_kind']]]+=1
   writer.add(row)
  counts={k:classes.get(k,0)for k in s['expected_classes']}
  if (rows,accepted,excluded,spans)!=(s['expected_records'],s['expected_accepted'],s['expected_excluded'],s['expected_spans'])or counts!=s['expected_classes']:raise ValueError('whole source population')
  reference_frame=frame(streams[2],ref);unchanged(before);receipt=writer.receipt();io.write(stem+'_ledger_complete.json',receipt)
 finally:writer.close()
 for q in summary.values():assert q['records']==q['complete']+q['censored']and q['complete']==q['length_sufficient']+q['histogram_only_sufficient']+q['not_certified']==q['original_compatible']+q['original_incompatible']
 changed=summary['marked_changed'];pred=prediction(changed['records'],changed['length_sufficient']+changed['histogram_only_sufficient'],changed['censored']);io.write(diagnostic,dict(algorithm='STREAM_COUNTER_INTERSECTION_PRIOR_PRODUCER_COSTS',no_new_actual_DP=True,no_source_text_output=True))
 return dict(input_frames=[v.frame()for v in streams],records=rows,accepted=accepted,excluded=excluded,classes=counts,marked_spans=spans,bound_by_class=summary,ledger=receipt,prediction_pass=pred,P1='MAJORITY_COST_EQUALITY_COUNT_CERTIFIED_ONLY'if pred is True else'MAJORITY_COST_EQUALITY_NOT_COUNT_CERTIFIED'if pred is False else'COUNT_CERTIFICATE_MAJORITY_UNASSESSED',no_new_actual_edit_distance_computation=True,count_bound_plus_supplied_annotation_upper_bound_not_order_irrelevance=True)
