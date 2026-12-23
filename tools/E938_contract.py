"""A: regex literal grammar and recursive typed-tree/window derivation."""
import re,json,hashlib,datetime,math
PATTERN=re.compile(r'(?<![A-Za-z0-9_:/@?&#=.-])https?://ieeexplore\.ieee\.org/(?:abstract/)?document/(?P<id>[1-9][0-9]{0,11})/?(?=$|[\s"\x27()\[\]{}<>`,])')
def project(e,call):
 if type(e)is not dict or type(e.get('index'))is not int or e['index']!=0 or e.get('call_args')!=call or type(e.get('tool_raised'))is not bool:raise ValueError('envelope')
 dates=[]
 for k in ['started_utc','finished_utc']:
  if type(e.get(k))is not str:raise ValueError('date type')
  d=datetime.datetime.fromisoformat(e[k].replace('Z','+00:00'))
  if d.tzinfo is None or d.utcoffset()!=datetime.timedelta(0):raise ValueError('UTC')
  dates.append(d)
 if dates[1]<dates[0]or len(json.dumps(e,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode())>2097152:raise ValueError('chronology/cap')
 nodes=0
 def tree(v,depth):
  nonlocal nodes
  nodes+=1
  if nodes>10000 or depth>16 or type(v)not in [dict,list,str,int,float,bool,type(None)]:raise ValueError('tree')
  if type(v)is str and any(0xd800<=ord(c)<=0xdfff for c in v):raise ValueError('scalar')
  if type(v)is float and not math.isfinite(v):raise ValueError('finite')
  if type(v)is dict:
   for key,value in v.items():
    if type(key)is not str:raise ValueError('key')
    tree(key,depth+1);tree(value,depth+1)
  elif type(v)is list:
   for value in v:tree(value,depth+1)
 tree(e,0);value=e['return_value'];serialized=json.dumps(value,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()
 if type(value)is str:mode='STRING';full=value
 elif type(value)is dict and type(value.get('content'))is list:mode='ORDERED_TEXT_BLOCKS';full='\n'.join(x['text']for x in value['content']if type(x)is dict and x.get('type')=='text'and type(x.get('text'))is str)
 else:mode='CANONICAL_JSON';full=json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)
 window=full[:8000];tail=full[8000:];rows=[];candidates=[]
 for m in PATTERN.finditer(window):
  a,b=m.span();doc=m.group('id');lo=max(0,a-512);hi=min(len(window),b+512);context=re.sub(r'\s+','',window[lo:hi]).casefold();key=('h-dibco2016'in context or'hdibco2016'in context)and('competition'in context or'contest'in context)
  reason='INELIGIBLE_WINDOW_EDGE'if b==len(window)and tail else'INELIGIBLE_CLOSED_DOCUMENT'if doc=='8270154'else'INELIGIBLE_CONTEXT'if not key else'RELATED_LITERAL_LEAD_ONLY';eligible=reason=='RELATED_LITERAL_LEAD_ONLY'
  rows.append(dict(start=a,end=b,URL=m.group(),document_ID=doc,context_start=lo,context_end=hi,registered_context_match=key,eligible=eligible,reason=reason))
  if len(rows)>32:raise ValueError('occurrence cap')
  if eligible:
   existing=next((x for x in candidates if x['document_ID']==doc),None)
   if existing is None:
    existing=dict(document_ID=doc,representative_URL=m.group(),first_occurrence_index=len(rows)-1,literal_occurrence_indices=[],literal_URLs_in_source_order=[]);candidates.append(existing)
   existing['literal_occurrence_indices'].append(len(rows)-1)
   if m.group()not in existing['literal_URLs_in_source_order']:existing['literal_URLs_in_source_order'].append(m.group())
   if len(candidates)>8:raise ValueError('candidate cap')
 return dict(representation=mode,full_representation_scalars=len(full),serialized_return_bytes=len(serialized),window_scalars=len(window),unread_remainder_scalars=len(tail),window=window,full_representation_UTF8_SHA256=hashlib.sha256(full.encode()).hexdigest(),window_UTF8_SHA256=hashlib.sha256(window.encode()).hexdigest(),unread_remainder_UTF8_SHA256=hashlib.sha256(tail.encode()).hexdigest(),JSON_nodes_checked=nodes,literal_occurrences=rows,unique_candidate_documents=candidates,selected_URL=candidates[0]['representative_URL']if candidates else None,selected_document_ID=candidates[0]['document_ID']if candidates else None,tool_raised=e['tool_raised'],prediction_pass=None if e['tool_raised']else bool(candidates),candidate_is_related_locator_not_work_identity_or_annotation_truth=True)
