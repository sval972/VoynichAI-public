"""Two finite capture-to-intent/preparation link checks, no visual judgments."""
def check_a(png,intent,capture):
 if type(png)is not dict or type(intent)is not dict or type(capture)is not dict:raise ValueError('capturelink objects')
 for key,other in [('bytes','PNG_bytes'),('SHA256','PNG_SHA256'),('dimensions','dimensions')]:
  if capture.get(key)!=png[key]or intent.get(other)!=png[key]:raise ValueError('capture identity links')
 if type(capture.get('bytes'))is not int or type(intent.get('PNG_bytes'))is not int:raise ValueError('integer sizes')
 for value in [capture.get('dimensions'),intent.get('dimensions')]:
  if type(value)is not list or len(value)!=2 or any(type(n)is not int or n<1 for n in value):raise ValueError('integer dimensions')
 if capture.get('status')!='MATCHED_PNG_RETURN'or capture.get('emit_ready')is not True or capture.get('detail')!='original'or capture.get('presentation_MIME')!='image/png'or capture.get('returned_declared_MIME')not in ['image/png','application/octet-stream']or capture.get('base64_characters_unchanged')is not True or capture.get('payload_retained_via_same_size_SHA256')is not True:raise ValueError('capture contract')
 if type(capture.get('MIME_prefix_only_conversion'))is not bool or capture['MIME_prefix_only_conversion']!=(capture['returned_declared_MIME']=='application/octet-stream'):raise ValueError('MIMEconversion')
 if type(intent.get('call_args'))is not dict or set(intent['call_args'])!={'path','detail'}or intent['call_args']['detail']!='original'or type(intent['call_args']['path'])is not str or not intent['call_args']['path']or type(intent.get('payload_path'))is not str or not intent['payload_path']or capture.get('payload_retained_as')!=intent['payload_path']:raise ValueError('intent path/detail')
 return True
def check_b(expected,plan,receipt):
 if any(type(x)!=dict for x in (expected,plan,receipt)):raise ValueError('object')
 if expected['bytes']!=receipt.get('bytes')or expected['bytes']!=plan.get('PNG_bytes')or type(receipt.get('bytes'))!=int or type(plan.get('PNG_bytes'))!=int:raise ValueError('bytes')
 if expected['SHA256']!=receipt.get('SHA256')or expected['SHA256']!=plan.get('PNG_SHA256')or expected['dimensions']!=receipt.get('dimensions')or expected['dimensions']!=plan.get('dimensions'):raise ValueError('hash/dimensions')
 for value in (receipt.get('dimensions'),plan.get('dimensions')):
  if type(value)!=list or len(value)!=2:raise ValueError('dimensions list')
  for n in value:
   if type(n)!=int or n<=0:raise ValueError('integer dimension')
 required={'status':'MATCHED_PNG_RETURN','emit_ready':True,'detail':'original','presentation_MIME':'image/png','base64_characters_unchanged':True,'payload_retained_via_same_size_SHA256':True}
 for k,v in required.items():
  if type(receipt.get(k))!=type(v)or receipt[k]!=v:raise ValueError('receipt metadata')
 label=receipt.get('returned_declared_MIME')
 if label not in ('application/octet-stream','image/png')or type(receipt.get('MIME_prefix_only_conversion'))!=bool or receipt['MIME_prefix_only_conversion']is not(label=='application/octet-stream'):raise ValueError('conversion')
 args=plan.get('call_args')
 if type(args)!=dict or sorted(args)!=['detail','path']or args['detail']!='original'or type(args['path'])!=str or len(args['path'])==0 or type(plan.get('payload_path'))!=str or len(plan['payload_path'])==0 or receipt.get('payload_retained_as')!=plan['payload_path']:raise ValueError('plan')
 return True
