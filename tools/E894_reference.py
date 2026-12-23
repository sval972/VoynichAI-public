import sys,os
from tools.E894_contract import TraceCap
def trace(invoke,source,keys,cap=8):
 identity=os.path.normcase(os.path.abspath(source));records=[];previous=sys.gettrace()
 def callback(frame,kind,data):
  if kind=='call':return callback if frame.f_code.co_name in ('worker','raw_file','state_check')and os.path.normcase(os.path.abspath(frame.f_code.co_filename))==identity else None
  if kind!='exception':return callback
  same=os.path.normcase(os.path.abspath(frame.f_code.co_filename))==identity;name=frame.f_code.co_name
  if not same or name not in ('worker','raw_file','state_check'):return callback
  if len(records)==cap:raise TraceCap('SOURCE_BOUND_EVENT_CAP')
  error_type,instance,unused=data;label=error_type.__name__
  if label not in ('KeyError','AssertionError','ValueError','TypeError','OSError','FileNotFoundError','PermissionError','UnicodeError','error'):label='UNKNOWN_OMITTED'
  selected=None
  if label=='KeyError':
   values=instance.args
   if len(values)==1 and isinstance(values[0],str)and type(values[0])is str and values[0]in keys:selected=values[0]
  records.append({'function':name,'line':int(frame.f_lineno),'exception_type':label,'key':selected,'key_omitted':label=='KeyError'and selected is None});return callback
 try:
  sys.settrace(callback);answer=invoke()
 finally:sys.settrace(previous)
 return {'markers':records,'trace_restored':sys.gettrace()is previous,'prior_trace_present':previous is not None,'validator_returned_valid':answer['valid'],'state_valid':answer['state']['valid'],'accepted_F64_returned':answer['F64']is not None}
