from pathlib import Path
import sys
from tools.E894_contract import TraceCap
def trace(invoke,source,keys,cap=8):
 source=Path(source).resolve();allowed={'worker','raw_file','state_check'};events=[];old=sys.gettrace()
 def hook(frame,event,arg):
  if event=='call':return hook if frame.f_code.co_name in allowed and Path(frame.f_code.co_filename).resolve()==source else None
  if event=='exception'and frame.f_code.co_name in allowed and Path(frame.f_code.co_filename).resolve()==source:
   if len(events)>=cap:raise TraceCap('SOURCE_BOUND_EVENT_CAP')
   typ,error,_=arg;name=typ.__name__;name=name if name in ['KeyError','AssertionError','ValueError','TypeError','OSError','FileNotFoundError','PermissionError','UnicodeError','error']else'UNKNOWN_OMITTED';key=error.args[0]if name=='KeyError'and len(error.args)==1 and type(error.args[0])is str and error.args[0]in keys else None;events.append(dict(function=frame.f_code.co_name,line=frame.f_lineno,exception_type=name,key=key,key_omitted=bool(name=='KeyError'and key is None)))
  return hook
 try:sys.settrace(hook);result=invoke()
 finally:sys.settrace(old)
 return dict(markers=events,trace_restored=sys.gettrace()is old,prior_trace_present=old is not None,validator_returned_valid=result['valid'],state_valid=result['state']['valid'],accepted_F64_returned=result['F64']is not None)
