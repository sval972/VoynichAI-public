import hashlib,json
from tools.E992_contract import pins,unchanged
from tools.E992_input_B import Reader
from tools.E992_calibration_B import analyse
from tools.E992_ledger_io import Writer,canonical
def digest(value):return hashlib.sha256(value.encode('utf8')).hexdigest()
def validate(row,public,s):
 if type(row)!=dict or type(public)!=dict or type(row.get('record_id'))!=str or len(row['record_id'])not in range(1,257)or type(row.get('source_path'))!=str or not row['source_path']:raise ValueError('source ID')
 first=row.get('byte_start');last=row.get('byte_end')
 if type(first)!=int or type(last)!=int or first<0 or last<=first or last>s['original_XML_bytes']or type(row.get('source_flags'))!=list:raise ValueError('source byte frame')
 status=row.get('status')
 if status=='excluded':
  if type(row.get('reason'))!=str or not row['reason']or any(key in row for key in ['facs','dipl','outside_chunks','spans','class']):raise ValueError('exclusion')
 elif status=='accepted':
  if row.get('reason')is not None or len(row['source_flags'])!=0 or type(row.get('spans'))!=list or type(row.get('outside_chunks'))!=list:raise ValueError('accepted structure')
  for role in ['facs','dipl']:
   if type(row.get(role))!=str or len(row[role])==0 or len(row[role])>32768:raise ValueError('literal reading')
  if len(row['outside_chunks'])!=len(row['spans'])+1 or any(type(v)!=str for v in row['outside_chunks']):raise ValueError('outside chunks')
  for pair in row['spans']:
   if type(pair)!=dict or sorted(pair)!=['dipl','facs']:raise ValueError('paired markers')
   for part in pair.values():
    if type(part)!=dict or sorted(part)!=['byte_end','byte_start','source_path','text']or type(part['text'])!=str or not part['text']or type(part['source_path'])!=str or not part['source_path']or type(part['byte_start'])!=int or type(part['byte_end'])!=int or not 0<=part['byte_start']<part['byte_end']<=s['original_XML_bytes']:raise ValueError('marker provenance')
  actual='unchanged'if len(row['spans'])==0 else'marked_unchanged'if row['facs']==row['dipl']else'marked_changed'
  if row.get('class')!=actual or len(row['spans'])==0 and row['facs']!=row['dipl']:raise ValueError('original classification')
 else:raise ValueError('decision tag')
 redacted={k:v for k,v in row.items()if k not in ['facs','dipl','outside_chunks','spans']}
 if status=='accepted':
  redacted['forms']={role:{'sha256':digest(row[role]),'codepoints':len(row[role])}for role in ['facs','dipl']};redacted['outside_chunks']=[{'sha256':digest(v),'codepoints':len(v)}for v in row['outside_chunks']];items=[]
  for pair in row['spans']:
   item={}
   for role,value in pair.items():item[role]={k:v for k,v in value.items()if k!='text'}|{'sha256':digest(value['text']),'codepoints':len(value['text'])}
   items.append(item)
  redacted['spans']=items
 if redacted!=public:raise ValueError('full public redaction disagreement')
def inspect_problem(s,diagnostic_path):
 from tools import E992_io as env
 bound=pins(s);streams=[Reader(item,s['decoded_stream_cap'],s['JSONL_line_cap'],s['record_cap'])for item in s['sources']];left=iter(streams[0]);right=iter(streams[1]);end=object();ids=set();total=accepted=excluded=span_total=0;classes={k:0 for k in s['expected_classes']}
 costs={'complete':0,'censored':0,'compatible':0,'incompatible':0,'global_cost_sum':0,'span_cost_sum':0,'gap_sum':0,'max_gap':None}
 outside={name:{'records':0,'outside_total':0,'agree':0,'contradict':0,'abstain':0,'outside_unassessed':0,'inside_unscored':0,'universal_pairs':0,'universal_censored_records':0,'contradicting_records':0}for name in ['unchanged','marked_changed','marked_unchanged']}
 stem=diagnostic_path.removesuffix('_diagnostics.json');ledger=stem+'_ledger.jsonl.gz';complete_path=stem+'_ledger_complete.json';writer=Writer(env.local(ledger),s['ledger_cap'])
 try:
  while True:
   row=next(left,end);public=next(right,end)
   if row is end and public is end:break
   if row is end or public is end:raise ValueError('source stream length')
   validate(row,public,s)
   if row['record_id']in ids:raise ValueError('duplicate ID')
   ids.add(row['record_id']);record={'ordinal':total,'record_id_SHA256':digest(row['record_id']),'source_path_SHA256':digest(row['source_path']),'source_byte_start':row['byte_start'],'source_byte_end':row['byte_end'],'decision':row['status'],'original_class':row.get('class'),'reason_SHA256':None if row['reason']is None else digest(row['reason']),'source_flags_SHA256':hashlib.sha256(canonical(row['source_flags'])).hexdigest(),'calibration':None,'reading_hashes':None};total+=1
   if row['status']=='excluded':excluded+=1
   else:
    accepted+=1;kind=row['class'];classes[kind]+=1;span_total+=len(row['spans']);markers=[]
    for pair in row['spans']:markers.append([pair['facs']['text'],pair['dipl']['text']])
    result=analyse(row['facs'],row['dipl'],row['outside_chunks'],markers,s['DP_cell_cap'],s['universal_D_cap']);record['calibration']=result;record['reading_hashes']={role:digest(row[role])for role in ['facs','dipl']}
    if kind=='marked_changed':
     if result['global_cost']is not None and result['span_cost']is not None:
      costs['complete']+=1
      if result['compatible']:costs['compatible']+=1
      else:costs['incompatible']+=1
      costs['global_cost_sum']+=result['global_cost'];costs['span_cost_sum']+=result['span_cost'];gap=result['span_cost']-result['global_cost'];costs['gap_sum']+=gap;costs['max_gap']=gap if costs['max_gap']is None or gap>costs['max_gap']else costs['max_gap']
     else:costs['censored']+=1
    view=outside[kind];view['records']+=1;view['outside_total']+=len(result['outside_pairs'])
    if result['universal_pairs']is None:view['universal_censored_records']+=1;view['outside_unassessed']+=len(result['outside_pairs'])
    else:
     view['agree']+=result['universal_outside_agree'];view['contradict']+=len(result['contradictions']);view['abstain']+=result['outside_abstentions'];view['inside_unscored']+=result['universal_unscored_inside'];view['universal_pairs']+=len(result['universal_pairs'])
     if len(result['contradictions'])>0:view['contradicting_records']+=1
   writer.add(record)
  if total!=s['expected_records']or accepted!=s['expected_accepted']or excluded!=s['expected_excluded']or classes!=s['expected_classes']or span_total!=s['expected_spans']:raise ValueError('frozen source inventory')
  for v in outside.values():assert v['outside_total']==v['agree']+v['contradict']+v['abstain']+v['outside_unassessed']
  unchanged(bound);receipt=writer.receipt();env.write(complete_path,receipt)
 finally:writer.close()
 prediction=False if costs['incompatible']>0 else True if classes['marked_changed']>0 and costs['censored']==0 else None
 output=dict(input_frames=[item.frame()for item in streams],records=total,accepted=accepted,excluded=excluded,classes=classes,marked_spans=span_total,changed_cost=costs,outside_by_class=outside,ledger=receipt,prediction_pass=prediction,P1='ANNOTATION_FRAME_INCOMPATIBILITY_OBSERVED'if prediction is False else'ALL_CHANGED_ANNOTATION_FRAMES_COMPATIBLE_ONLY'if prediction is True else'CONTROL_COST_CENSORED_OR_NO_SUPPORT',editorial_truth_not_physical_glyph_truth=True,no_representative_path_or_source_text_output=True)
 env.write(diagnostic_path,dict(algorithm='BOUNDED_ZLIB_BYTE_SCAN_ANTIDIAGONAL_COST_SEGMENT_WALK',ledger_path=ledger,completion_receipt=complete_path,input_gzip_members=[v.members for v in streams],terminal_zero_padding_bytes=[v.padding for v in streams],source_text_not_emitted=True));return output
