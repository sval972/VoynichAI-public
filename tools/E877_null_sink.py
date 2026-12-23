"""Specific pre-open NUL evidence; no atomic check of a later Python handle."""
from tools import E876_null_producer as p,E876_null_reference as q

def check(query=p.query,api=None):
 raw,count,error=query();mapping=p.classify(raw,count,error)
 result=dict(raw_UTF16LE_hex=raw.hex(),mapping=mapping,open_attempted=False,
             handle_valid=False,filetype=None,close_attempted=False,close_ok=False,
             errors={},ready=False)
 if not mapping['mapping_exact'] or error!=0:return result
 if api is None:api=q.Native()
 result['open_attempted']=True;handle,err=api.open('\\\\.\\NUL');result['errors']['open']=err
 valid=type(handle)is int and handle not in [0,-1,0xFFFFFFFF,0xFFFFFFFFFFFFFFFF]
 if not valid:return result
 result['handle_valid']=True
 try:
  kind,err=api.filetype(handle);result['filetype']=kind;result['errors']['type']=err
 finally:
  result['close_attempted']=True;ok,err=api.close(handle);result['close_ok']=ok;result['errors']['close']=err
 result['ready']=bool(type(result['filetype'])is int and result['filetype']==2 and result['close_ok']is True and all(type(e)is int and e==0 for e in result['errors'].values()))
 return result

def independently_valid(value):
 try:
  raw=bytes.fromhex(value['raw_UTF16LE_hex']);m=value['mapping']
  again=q.classify(raw,m['return_chars'],m['last_error'])
  return bool(again==m and again['mapping_exact'] and type(m['last_error'])is int and m['last_error']==0 and value['open_attempted']is True and value['handle_valid']is True and type(value['filetype'])is int and value['filetype']==2 and value['close_attempted']is True and value['close_ok']is True and set(value['errors'])=={'open','type','close'} and all(type(e)is int and e==0 for e in value['errors'].values()) and value['ready']is True)
 except (KeyError,ValueError,TypeError):return False

class Admission:
 def __init__(self,checker=check):
  self.checker=checker;self.initial=checker();self.allowed=[]
  if not independently_valid(self.initial):raise ValueError('specific null sink initial identity/type/close NOT_READY')
 def allows(self,original,canonical):
  if type(original)is not str or original not in ['nul','NUL','\\\\.\\NUL'] or str(canonical)!='\\\\.\\NUL':return False
  evidence=self.checker()
  if not independently_valid(evidence):return False
  self.allowed.append(dict(original_literal=original,canonical='\\\\.\\NUL',evidence=evidence));return True

def fake_ready():
 raw='\\Device\\Null\x00\x00'.encode('utf-16-le');raw+=b'\0'*(2048-len(raw))
 return check(lambda:(raw,14,0),q.Fake({}))
