def describe(value,field,spec):
 label='.'.join((type(value).__module__,type(value).__qualname__));ok=False;normalized=None
 if field=='platform_version':
  if type(value)is tuple and len(value)==3:
   ok=True;out=[]
   for i,x in enumerate(value):
    if type(x)is not int or x<spec['integer_min'] or x>spec['integer_max'] or i in [0,2] and x<=0:ok=False
    out.append(x)
   if ok:normalized=out
  status='COMPLETE' if ok else 'UNKNOWN_SHAPE_OR_BOUNDS'
 else:
  if field=='service_pack':ok=type(value)is str and len(value)<=spec['string_scalar_cap'] and all(ord(c)<55296 or ord(c)>57343 for c in value)
  elif type(value)is int:ok=spec['integer_min']<=value<=spec['integer_max']
  if ok:normalized=value
  status='COMPLETE' if ok else 'UNKNOWN_UNSUPPORTED_OR_BOUNDS'
 return dict(status=status,type=label,value=normalized)
def capture(query,spec):
 out=dict(ready=False,query_calls=0,observation=None,result_object_type=None,diagnostic=None)
 if not callable(query):out['diagnostic']={'type':'API_UNAVAILABLE','message':'No callable sys.getwindowsversion'};return out
 try:
  out['query_calls']+=1;obj=query();out['result_object_type']='.'.join((type(obj).__module__,type(obj).__qualname__));sequence={'status':'UNKNOWN_SHAPE','items':[]}
  try:
   count=len(obj)
   if count==spec['sequence_length'] and count<=spec['sequence_cap']:
    original=[];iterator=iter(obj)
    for _ in range(spec['sequence_cap']+1):
     try:item=next(iterator)
     except StopIteration:break
     original.append(item)
    if len(original)!=count:raise ValueError('changed sequence length')
    sequence['items']=[describe(item,'service_pack' if i==4 else 'sequence_integer',spec) for i,item in enumerate(original)];sequence['status']='COMPLETE' if not any(x['status']!='COMPLETE' for x in sequence['items']) else 'UNKNOWN_ITEM'
  except (TypeError,IndexError,ValueError):pass
  named={}
  for field in reversed(spec['named_fields']):
   try:item=getattr(obj,field)
   except AttributeError:named[field]={'status':'UNKNOWN_ABSENT','type':None,'value':None}
   else:named[field]=describe(item,field,spec)
  checks={};checks['sequence_five_typed']=sequence['status']=='COMPLETE';checks['required_named_present']=not any(named[n]['status']!='COMPLETE' for n in spec['required_named_fields']);checks['all_present_fields_supported']=not any(d['status']not in ('COMPLETE','UNKNOWN_ABSENT') for d in named.values());consistency=checks['sequence_five_typed']
  if consistency:
   names=('major','minor','build','platform','service_pack')
   for i in range(5):
    record=named[names[i]]
    if record['status']=='UNKNOWN_ABSENT':continue
    if record['status']!='COMPLETE' or record['value']!=sequence['items'][i]['value']:consistency=False
  checks['named_sequence_consistency']=bool(consistency);out['observation']=dict(sequence=sequence,named=named,checks=checks,platform_version_and_compatibility_triplet_kept_separate=True);out['ready']=False not in checks.values()
 except (OSError,RuntimeError,ValueError,TypeError,AttributeError) as error:
  args=error.args;message=args[0] if args and type(args[0])is str and len(args[0])<=256 else 'BOUNDED_API_REFUSAL';out['diagnostic']=dict(type=type(error).__name__,message=message)
 return out
