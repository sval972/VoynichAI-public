import hashlib,json
from tools.E993_contract import pins,frame
from tools.E991_contract import unchanged
from tools.E991_input_B import Reader
from tools.E991_control_B import validate
from tools.E993_bounds_B import analyse,prediction
from tools.E991_ledger_io import Writer,canonical
def digest(x):return hashlib.sha256(x.encode('utf8')).hexdigest()
def inspect_problem(spec,diagnostic):
 from tools import E993_io as env
 bound=pins(spec);s=spec['base_source_spec'];reference=spec['reference_ledgers']['reference'];readers=[Reader(d,s['decoded_stream_cap'],s['JSONL_line_cap'],s['record_cap'])for d in [*s['sources'],reference]];left,right,numbers=[iter(v)for v in readers];stop=object();ids=set();total=accepted=excluded=span_total=0;classes={k:0 for k in s['expected_classes']}
 summary={k:dict(records=0,complete=0,censored=0,length_sufficient=0,histogram_only_sufficient=0,not_certified=0,length_lower_sum=0,count_lower_sum=0,reference_global_sum=0,reference_span_sum=0,order_gap_sum=0,order_positive_records=0,original_compatible=0,original_incompatible=0,max_order_gap=None)for k in ['unchanged','marked_changed','marked_unchanged']}
 stem=diagnostic.removesuffix('_diagnostics.json');writer=Writer(env.local(stem+'_ledger.jsonl.gz'),spec['ledger_cap'])
 try:
  while True:
   record=next(left,stop);public=next(right,stop);prior=next(numbers,stop)
   if record is stop and public is stop and prior is stop:break
   if record is stop or public is stop or prior is stop:raise ValueError('stream lengths')
   validate(record,public,s)
   if record['record_id']in ids:raise ValueError('duplicate record')
   ids.add(record['record_id']);header={'ordinal':total,'record_id_SHA256':digest(record['record_id']),'source_path_SHA256':digest(record['source_path']),'source_byte_start':record['byte_start'],'source_byte_end':record['byte_end'],'decision':record['status'],'original_class':record.get('class'),'reason_SHA256':None if record['reason']is None else digest(record['reason']),'source_flags_SHA256':hashlib.sha256(canonical(record['source_flags'])).hexdigest()}
   if type(prior)!=dict or set(prior)!=set(header)|{'calibration','reading_hashes'}or {k:prior[k]for k in header}!=header or any(type(prior[k])!=int for k in ['ordinal','source_byte_start','source_byte_end']):raise ValueError('reference numeric identity')
   result={**header,'reference_numeric_row_SHA256':hashlib.sha256(canonical(prior)).hexdigest(),'reading_hashes':prior['reading_hashes'],'count_certificate':None};total+=1
   if record['status']=='excluded':
    excluded+=1
    if prior['reading_hashes']is not None or prior['calibration']is not None:raise ValueError('excluded old result')
   else:
    accepted+=1;kind=record['class'];classes[kind]+=1;span_total+=len(record['spans'])
    if prior['reading_hashes']!={k:digest(record[k])for k in ['facs','dipl']}:raise ValueError('reference reading identities')
    for role in ['facs','dipl']:
     cursor=0
     for index,chunk in enumerate(record['outside_chunks']):
      if record[role][cursor:cursor+len(chunk)]!=chunk:raise ValueError('outside slice')
      cursor+=len(chunk)
      if index<len(record['spans']):
       text=record['spans'][index][role]['text']
       if record[role][cursor:cursor+len(text)]!=text:raise ValueError('span slice')
       cursor+=len(text)
     if cursor!=len(record[role]):raise ValueError('unconsumed reading')
    value=analyse(record['facs'],record['dipl'],prior['calibration']);result['count_certificate']=value;stats=summary[kind];stats['records']+=1;stats['length_lower_sum']+=value['length_lower'];stats['count_lower_sum']+=value['count_lower']
    if value['reference_global_cost']is not None:
     stats['reference_global_sum']+=value['reference_global_cost'];stats['order_gap_sum']+=value['order_gap']
     if value['order_gap']>0:stats['order_positive_records']+=1
     if stats['max_order_gap']is None or value['order_gap']>stats['max_order_gap']:stats['max_order_gap']=value['order_gap']
    if value['reference_span_cost']is not None:stats['reference_span_sum']+=value['reference_span_cost']
    if not value['cost_complete']:stats['censored']+=1
    else:
     stats['complete']+=1;stats['original_compatible'if value['reference_compatible']else'original_incompatible']+=1
     category=value['certificate_kind'];field='length_sufficient'if category=='LENGTH_SUFFICIENT'else'histogram_only_sufficient'if category=='HISTOGRAM_ONLY_SUFFICIENT'else'not_certified';stats[field]+=1
   writer.add(result)
  if total!=s['expected_records']or accepted!=s['expected_accepted']or excluded!=s['expected_excluded']or classes!=s['expected_classes']or span_total!=s['expected_spans']:raise ValueError('original frame totals')
  frame(readers[2],reference);unchanged(bound);saved=writer.receipt();env.write(stem+'_ledger_complete.json',saved)
 finally:writer.close()
 for stats in summary.values():assert stats['records']==stats['complete']+stats['censored']and stats['complete']==sum(stats[k]for k in ['length_sufficient','histogram_only_sufficient','not_certified'])==stats['original_compatible']+stats['original_incompatible']
 q=summary['marked_changed'];pred=prediction(q['records'],q['length_sufficient']+q['histogram_only_sufficient'],q['censored']);env.write(diagnostic,dict(algorithm='BOUNDED_ZLIB_SORT_MERGE_PRIOR_REFERENCE_COSTS',no_new_actual_DP=True,no_source_text_output=True))
 return {'input_frames':[r.frame()for r in readers],'records':total,'accepted':accepted,'excluded':excluded,'classes':classes,'marked_spans':span_total,'bound_by_class':summary,'ledger':saved,'prediction_pass':pred,'P1':'MAJORITY_COST_EQUALITY_COUNT_CERTIFIED_ONLY'if pred is True else'MAJORITY_COST_EQUALITY_NOT_COUNT_CERTIFIED'if pred is False else'COUNT_CERTIFICATE_MAJORITY_UNASSESSED','no_new_actual_edit_distance_computation':True,'count_bound_plus_supplied_annotation_upper_bound_not_order_irrelevance':True}
