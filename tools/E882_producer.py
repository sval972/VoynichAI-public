def typename(value):return type(value).__module__+'.'+type(value).__qualname__
def bounded(value,name,spec):
 kind=typename(value)
 if name=='platform_version':
  good=type(value)is tuple and len(value)==3 and all(type(x)is int and spec['integer_min']<=x<=spec['integer_max'] for x in value) and value[0]>0 and value[2]>0
  return dict(status='COMPLETE' if good else 'UNKNOWN_SHAPE_OR_BOUNDS',type=kind,value=list(value) if good else None)
 if name=='service_pack':
  good=type(value)is str and len(value)<=spec['string_scalar_cap'] and not any(0xD800<=ord(c)<=0xDFFF for c in value)
 else:good=type(value)is int and spec['integer_min']<=value<=spec['integer_max']
 return dict(status='COMPLETE' if good else 'UNKNOWN_UNSUPPORTED_OR_BOUNDS',type=kind,value=value if good else None)
def capture(query,spec):
 result=dict(ready=False,query_calls=0,observation=None,result_object_type=None,diagnostic=None)
 if not callable(query):result['diagnostic']={'type':'API_UNAVAILABLE','message':'No callable sys.getwindowsversion'};return result
 try:
  result['query_calls']=1;value=query();result['result_object_type']=typename(value);named={}
  for name in spec['named_fields']:
   try:entry=getattr(value,name)
   except AttributeError:named[name]=dict(status='UNKNOWN_ABSENT',type=None,value=None)
   else:named[name]=bounded(entry,name,spec)
  sequence=dict(status='UNKNOWN_SHAPE',items=[])
  try:
   length=len(value)
   if length==spec['sequence_length'] and length<=spec['sequence_cap']:
    items=[bounded(value[i],'service_pack' if i==4 else 'sequence_integer',spec) for i in range(length)];sequence=dict(status='COMPLETE' if all(x['status']=='COMPLETE' for x in items) else 'UNKNOWN_ITEM',items=items)
  except (TypeError,IndexError,ValueError):pass
  checks=dict(sequence_five_typed=sequence['status']=='COMPLETE',required_named_present=all(named[n]['status']=='COMPLETE' for n in spec['required_named_fields']),all_present_fields_supported=all(row['status']in ['COMPLETE','UNKNOWN_ABSENT'] for row in named.values()))
  consistent=checks['sequence_five_typed']
  if consistent:
   for i,name in enumerate(['major','minor','build','platform','service_pack']):
    entry=named[name]
    if entry['status']!='UNKNOWN_ABSENT':consistent=consistent and entry['status']=='COMPLETE' and entry['value']==sequence['items'][i]['value']
  checks['named_sequence_consistency']=bool(consistent);result['observation']=dict(sequence=sequence,named=named,checks=checks,platform_version_and_compatibility_triplet_kept_separate=True);result['ready']=all(checks.values())
 except (OSError,RuntimeError,ValueError,TypeError,AttributeError) as e:result['diagnostic']=dict(type=type(e).__name__,message=e.args[0] if e.args and type(e.args[0])is str and len(e.args[0])<=256 else 'BOUNDED_API_REFUSAL')
 return result
