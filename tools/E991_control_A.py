import hashlib,json
from collections import Counter
from tools.E991_contract import pins,unchanged
from tools.E991_input_A import Reader
from tools.E991_calibration_A import analyse
from tools.E991_ledger_io import Writer,canonical
from src.corpus.abbreviation_pairs import public_row
def hash_text(x):return hashlib.sha256(x.encode('utf8')).hexdigest()
def validate(r,p,s):
 if type(r)is not dict or type(p)is not dict or type(r.get('record_id'))is not str or not 1<=len(r['record_id'])<=256 or type(r.get('source_path'))is not str or not r['source_path']:raise ValueError('record identity')
 if any(type(r.get(k))is not int for k in ['byte_start','byte_end'])or not 0<=r['byte_start']<r['byte_end']<=s['original_XML_bytes']or type(r.get('source_flags'))is not list:raise ValueError('source coordinates')
 if r.get('status')=='excluded':
  if type(r.get('reason'))is not str or not r['reason']or any(k in r for k in ['facs','dipl','outside_chunks','spans','class']):raise ValueError('excluded frame')
 elif r.get('status')=='accepted':
  if r.get('reason')is not None or r['source_flags']!=[]or any(type(r.get(k))is not str or not 1<=len(r[k])<=32768 for k in ['facs','dipl'])or type(r.get('spans'))is not list or type(r.get('outside_chunks'))is not list:raise ValueError('accepted frame')
  if len(r['outside_chunks'])!=len(r['spans'])+1 or any(type(v)is not str for v in r['outside_chunks']):raise ValueError('outside chunk frame')
  for span in r['spans']:
   if type(span)is not dict or set(span)!={'facs','dipl'}:raise ValueError('span roles')
   for v in span.values():
    if type(v)is not dict or set(v)!={'text','source_path','byte_start','byte_end'}or type(v['text'])is not str or not v['text']or type(v['source_path'])is not str or not v['source_path']or type(v['byte_start'])is not int or type(v['byte_end'])is not int or not 0<=v['byte_start']<v['byte_end']<=s['original_XML_bytes']:raise ValueError('span source frame')
  expected='unchanged'if not r['spans']else'marked_unchanged'if r['facs']==r['dipl']else'marked_changed'
  if r.get('class')!=expected or not r['spans']and r['facs']!=r['dipl']:raise ValueError('original class')
 else:raise ValueError('original decision')
 if public_row(r)!=p:raise ValueError('public/source full redaction correspondence')
def inspect_problem(s,diagnostic_path):
 from tools import E991_io as io
 before=pins(s);readers=[Reader(v,s['decoded_stream_cap'],s['JSONL_line_cap'],s['record_cap'])for v in s['sources']];iterators=[iter(v)for v in readers];sentinel=object();classes=Counter();seen=set();accepted=excluded=spans=rows=0
 cost=dict(complete=0,censored=0,compatible=0,incompatible=0,global_cost_sum=0,span_cost_sum=0,gap_sum=0,max_gap=None)
 outside={k:dict(records=0,outside_total=0,agree=0,contradict=0,abstain=0,outside_unassessed=0,inside_unscored=0,universal_pairs=0,universal_censored_records=0,contradicting_records=0)for k in ['unchanged','marked_changed','marked_unchanged']}
 stem=diagnostic_path.removesuffix('_diagnostics.json');ledger=stem+'_ledger.jsonl.gz';receipt=stem+'_ledger_complete.json';writer=Writer(io.local(ledger),s['ledger_cap'])
 try:
  while True:
   r=next(iterators[0],sentinel);p=next(iterators[1],sentinel)
   if r is sentinel and p is sentinel:break
   if r is sentinel or p is sentinel:raise ValueError('paired stream length')
   validate(r,p,s)
   if r['record_id']in seen:raise ValueError('duplicate source record ID')
   seen.add(r['record_id']);row=dict(ordinal=rows,record_id_SHA256=hash_text(r['record_id']),source_path_SHA256=hash_text(r['source_path']),source_byte_start=r['byte_start'],source_byte_end=r['byte_end'],decision=r['status'],original_class=r.get('class'),reason_SHA256=None if r['reason']is None else hash_text(r['reason']),source_flags_SHA256=hashlib.sha256(canonical(r['source_flags'])).hexdigest(),calibration=None,reading_hashes=None);rows+=1
   if r['status']=='excluded':excluded+=1
   else:
    accepted+=1;kind=r['class'];classes[kind]+=1;spans+=len(r['spans']);pairs=[[v['facs']['text'],v['dipl']['text']]for v in r['spans']];v=analyse(r['facs'],r['dipl'],r['outside_chunks'],pairs,s['DP_cell_cap'],s['universal_D_cap']);row['calibration']=v;row['reading_hashes']={k:hash_text(r[k])for k in ['facs','dipl']}
    if kind=='marked_changed':
     if v['cost_complete']:
      cost['complete']+=1;cost['compatible'if v['compatible']else'incompatible']+=1;cost['global_cost_sum']+=v['global_cost'];cost['span_cost_sum']+=v['span_cost'];cost['gap_sum']+=v['cost_gap'];cost['max_gap']=v['cost_gap']if cost['max_gap']is None else max(cost['max_gap'],v['cost_gap'])
     else:cost['censored']+=1
    q=outside[kind];q['records']+=1;q['outside_total']+=v['outside_count']
    if v['universal_status']=='COMPLETE':
     q['agree']+=v['universal_outside_agree'];q['contradict']+=v['universal_outside_contradict'];q['abstain']+=v['outside_abstentions'];q['inside_unscored']+=v['universal_unscored_inside'];q['universal_pairs']+=len(v['universal_pairs']);q['contradicting_records']+=int(v['universal_outside_contradict']>0)
    else:q['universal_censored_records']+=1;q['outside_unassessed']+=v['outside_count']
   writer.add(row)
  expected={k:classes.get(k,0)for k in s['expected_classes']}
  if rows!=s['expected_records']or accepted!=s['expected_accepted']or excluded!=s['expected_excluded']or expected!=s['expected_classes']or spans!=s['expected_spans']:raise ValueError('complete original frame counts')
  for q in outside.values():assert q['outside_total']==q['agree']+q['contradict']+q['abstain']+q['outside_unassessed']
  unchanged(before);saved=writer.receipt();io.write(receipt,saved)
 finally:writer.close()
 changed=classes.get('marked_changed',0);prediction=False if cost['incompatible']else True if changed>0 and cost['censored']==0 else None
 result=dict(input_frames=[v.frame()for v in readers],records=rows,accepted=accepted,excluded=excluded,classes=expected,marked_spans=spans,changed_cost=cost,outside_by_class=outside,ledger=saved,prediction_pass=prediction,P1='ANNOTATION_FRAME_INCOMPATIBILITY_OBSERVED'if prediction is False else'ALL_CHANGED_ANNOTATION_FRAMES_COMPATIBLE_ONLY'if prediction is True else'CONTROL_COST_CENSORED_OR_NO_SUPPORT',editorial_truth_not_physical_glyph_truth=True,no_representative_path_or_source_text_output=True)
 io.write(diagnostic_path,dict(algorithm='STREAM_GZIP_ROW_COST_REBUILD_CHUNKS_DICTIONARY_ANCHORS',ledger_path=ledger,completion_receipt=receipt,source_text_not_emitted=True));return result
