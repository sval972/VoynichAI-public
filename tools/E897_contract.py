"""Retained tool-wrapper validation and prospectively fixed documentary windows."""
import json,hashlib
FIELDS=['source_identity','forward_encoding','inverse','ambiguity_policy','external_semantic_anchors','two_complete_known_answer_derivations']
def representation(value):
 if isinstance(value,str):return 'STRING',value
 if isinstance(value,dict)and isinstance(value.get('content'),list):
  pieces=[v['text']for v in value['content']if isinstance(v,dict)and v.get('type')=='text'and isinstance(v.get('text'),str)]
  return 'ORDERED_TEXT_BLOCKS','\n'.join(pieces)
 return 'CANONICAL_JSON',json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)
def validate(envelope,call,index):
 if not isinstance(envelope,dict)or envelope.get('index')!=index or type(envelope.get('index'))is not int or envelope.get('call_args')!=call:raise ValueError('call order or arguments')
 if not isinstance(envelope.get('started_utc'),str)or not isinstance(envelope.get('finished_utc'),str)or envelope['started_utc']>envelope['finished_utc']:raise ValueError('chronology')
 value=envelope['return_value'];serialized=json.dumps(value,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode('utf8')
 if len(serialized)>2097152:raise ValueError('return cap')
 mode,full=representation(value);window=full[:8000]
 return dict(index=index,URL=call['open'][0]['ref_id'],representation=mode,full_representation_scalars=len(full),window_scalars=len(window),unread_remainder_scalars=len(full)-len(window),window=window,serialized_return_bytes=len(serialized),tool_exception_recorded=envelope.get('tool_raised')is True,window_UTF8_SHA256=hashlib.sha256(window.encode('utf8')).hexdigest())
def assessment(windows,observations):
 if not isinstance(observations,list)or len(observations)!=2:raise ValueError('assessment count')
 results=[]
 for w,o in zip(windows,observations):
  if o.get('index')!=w['index']or set(o.get('fields',{}))!=set(FIELDS):raise ValueError('assessment shape')
  for name,item in o['fields'].items():
   if item.get('status')not in ['YES','NOT_VISIBLE_IN_REGISTERED_WINDOW','NOT_READY','UNKNOWN']:raise ValueError('assessment status')
   anchors=item.get('anchors')
   if not isinstance(anchors,list)or len(anchors)>6 or any(not isinstance(t,str)or not t or len(t)>500 or t not in w['window']for t in anchors):raise ValueError('assessment anchor')
   if item['status']=='YES'and not anchors:raise ValueError('unanchored YES')
  results.append(dict(index=w['index'],full_semantic_method_admitted=all(o['fields'][k]['status']=='YES'for k in FIELDS),fields=o['fields'],documentary_window_only=True))
 return dict(witnesses=results,any_full_semantic_method_admitted=any(x['full_semantic_method_admitted']for x in results),prediction_no_full_semantic_decoder_admitted=not any(x['full_semantic_method_admitted']for x in results))
