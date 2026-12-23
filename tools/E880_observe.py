"""Bounded pre-denial observations; no source lines, locals or env values."""
import os,sys,re
from datetime import datetime,timezone
DEFAULT=dict(process_event_cap=32,frame_prefix_cap=32,argv_item_cap=64,command_scalar_cap=8192,field_scalar_cap=2048,frame_field_scalar_cap=1024)
SECRET=re.compile(r'(?i)(?:password|passwd|secret|token|authorization|credential|auth|api[_-]?key)\s*[=:]|^--?(?:password|passwd|secret|token|authorization|credential|auth|api[_-]?key)(?:=|$)|[a-z][a-z0-9+.-]*://[^/\s]*@')

def scalar_text(value,cap):
 if type(value)is not str:return False
 return len(value)<=cap and not any(0xD800<=ord(c)<=0xDFFF for c in value)

def command(event,args,limits):
 # Never inspect the Popen fourth/env argument or unsupported event layouts.
 if event=='subprocess.Popen' and type(args)is tuple and len(args)>=3:fields=[args[0],args[1],args[2]]
 elif event=='os.system' and type(args)is tuple and len(args)>=1:fields=[None,args[0],None]
 else:return dict(status='UNKNOWN_UNSUPPORTED_EVENT_LAYOUT',environment_values_omitted=True)
 budget=[0];sensitive=[False]
 def encode(value,sequence=False):
  if value is None:return dict(kind='None')
  if type(value)is str:
   if not scalar_text(value,limits['field_scalar_cap']):raise ValueError('UNKNOWN_OVERSIZE_OR_NONSCALAR_STRING')
   budget[0]+=len(value);sensitive[0]=sensitive[0] or SECRET.search(value)is not None;return dict(kind='str',value=value)
  if type(value)is bytes:
   if len(value)>limits['field_scalar_cap']:raise ValueError('UNKNOWN_OVERSIZE_BYTES')
   budget[0]+=len(value)
   ascii_value=value.decode('ascii',errors='ignore')
   sensitive[0]=sensitive[0] or SECRET.search(ascii_value)is not None;return dict(kind='bytes',hex=value.hex())
  if sequence and type(value)in [list,tuple]:
   if len(value)>limits['argv_item_cap']:raise ValueError('UNKNOWN_ARGV_ITEM_CAP')
   return dict(kind='list' if type(value)is list else 'tuple',items=[encode(x) for x in value])
  raise ValueError('UNKNOWN_UNSUPPORTED_VALUE_TYPE')
 try:
  normalized=[encode(fields[0]),encode(fields[1],True),encode(fields[2])]
  if budget[0]>limits['command_scalar_cap']:raise ValueError('UNKNOWN_TOTAL_COMMAND_CAP')
  if sensitive[0]:return dict(status='REDACTED_SENSITIVE_PATTERN',environment_values_omitted=True)
  return dict(status='COMPLETE',executable=normalized[0],argv=normalized[1],cwd=normalized[2],content_units=budget[0],environment_values_omitted=True)
 except ValueError as e:return dict(status=e.args[0],environment_values_omitted=True)

def frames(frame,limits):
 output=[];complete=True;cursor=frame
 try:
  while cursor is not None and len(output)<limits['frame_prefix_cap']:
   code=cursor.f_code;module=cursor.f_globals.get('__name__');function=code.co_name;filename=code.co_filename;line=cursor.f_lineno;cap=limits['frame_field_scalar_cap']
   if not all(scalar_text(v,cap) for v in [module,function,filename]) or type(line)is not int or line<0:complete=False;break
   output.append(dict(module=module,function=function,filename=filename,line=line));cursor=cursor.f_back
  return dict(status='COMPLETE_BOUNDED_PREFIX' if complete else 'UNKNOWN_UNSUPPORTED_FRAME_FIELD',frames=output,prefix_truncated=cursor is not None,source_lines_locals_environment_read=False)
 finally:del cursor

def observe(event,args,stage,index,denial_index,limits,frame=None):
 if frame is None:frame=sys._getframe(1)
 try:return dict(index=index,denial_index=denial_index,event=event,utc=datetime.now(timezone.utc).isoformat(),pid=os.getpid(),declared_stage=stage,command=command(event,args,limits),callframes=frames(frame,limits),observed_before_policy_denial=True,executed_child_authorized=False)
 finally:del frame
