import hashlib
def classify(raw,count,error,cap=1024):
 result=dict(return_chars=count,last_error=error,buffer_bytes=len(raw),buffer_SHA256=hashlib.sha256(raw).hexdigest(),reply_valid=False,targets=[],mapping_exact=False)
 if type(count)!=int or type(cap)!=int or not 0<cap<=1024 or count<1 or count>cap or len(raw)!=cap*2:return result
 units=[raw[i]+256*raw[i+1] for i in range(0,count*2,2)];characters=[];i=0
 while i<len(units):
  first=units[i];i+=1
  if 0xD800<=first<=0xDBFF:
   if i==len(units) or not 0xDC00<=units[i]<=0xDFFF:return result
   first=0x10000+(first-0xD800)*1024+units[i]-0xDC00;i+=1
  elif 0xDC00<=first<=0xDFFF:return result
  characters.append(chr(first))
 if not characters or characters[-1]!='\x00':return result
 while characters and characters[-1]=='\x00':characters.pop()
 targets=''.join(characters).split('\x00')
 if any(t=='' for t in targets):return result
 result.update(reply_valid=True,targets=targets,mapping_exact=(len(targets)==1 and targets[0]=='\\Device\\Null'));return result
def query():
 import ctypes,os
 if os.name!='nt' or ctypes.sizeof(ctypes.c_wchar)!=2:raise ValueError('Windows wide-character API unavailable')
 dll=ctypes.WinDLL('kernel32',use_last_error=True);call=dll.QueryDosDeviceW;call.argtypes=[ctypes.c_wchar_p,ctypes.POINTER(ctypes.c_wchar),ctypes.c_uint32];call.restype=ctypes.c_uint32;array=(ctypes.c_wchar*1024)();ctypes.set_last_error(0);number=int(call('NUL',array,1024));error=int(ctypes.get_last_error());raw=bytes((ctypes.c_ubyte*2048).from_address(ctypes.addressof(array)));return raw,number,error
class Native:
 def __init__(self):
  import ctypes
  from ctypes import wintypes as w
  self.c=ctypes;self.dll=ctypes.WinDLL('kernel32',use_last_error=True);self.dll.CreateFileW.argtypes=[w.LPCWSTR,w.DWORD,w.DWORD,w.LPVOID,w.DWORD,w.DWORD,w.HANDLE];self.dll.CreateFileW.restype=w.HANDLE;self.dll.GetFileType.argtypes=[w.HANDLE];self.dll.GetFileType.restype=w.DWORD;self.dll.WriteFile.argtypes=[w.HANDLE,w.LPCVOID,w.DWORD,ctypes.POINTER(w.DWORD),w.LPVOID];self.dll.WriteFile.restype=w.BOOL;self.dll.CloseHandle.argtypes=[w.HANDLE];self.dll.CloseHandle.restype=w.BOOL
 def open(self,path):
  self.c.set_last_error(0);value=self.dll.CreateFileW(path,0x40000000,3,None,3,0,None);return value,self.c.get_last_error()
 def filetype(self,handle):
  self.c.set_last_error(0);value=int(self.dll.GetFileType(handle));return value,self.c.get_last_error()
 def write(self,handle,payload):
  count=self.c.c_uint32(0);buffer=self.c.create_string_buffer(payload);self.c.set_last_error(0);ok=bool(self.dll.WriteFile(handle,buffer,len(payload),self.c.byref(count),None));return ok,int(count.value),self.c.get_last_error()
 def close(self,handle):
  self.c.set_last_error(0);ok=bool(self.dll.CloseHandle(handle));return ok,self.c.get_last_error()
class Fake:
 def __init__(self,spec):self.spec=spec;self.calls=[]
 def open(self,path):self.calls.append('open');return self.spec.get('handle',42),self.spec.get('open_error',0)
 def filetype(self,handle):self.calls.append('filetype');return self.spec.get('filetype',2),self.spec.get('type_error',0)
 def write(self,handle,payload):self.calls.append('write');return self.spec.get('write_ok',True),self.spec.get('written',len(payload)),self.spec.get('write_error',0)
 def close(self,handle):self.calls.append('close');return self.spec.get('close_ok',True),self.spec.get('close_error',0)
def probe(mapping,api,path='\\\\.\\NUL',payload=b'SYNTHETIC_E876_ONLY'):
 value=dict(open_attempted=False,handle_valid=False,filetype=None,write_attempted=False,write_ok=False,bytes_written=0,close_attempted=False,close_ok=False,errors={},ready=False)
 if not mapping['mapping_exact']:return value
 if path!='\\\\.\\NUL' or payload!=b'SYNTHETIC_E876_ONLY':raise ValueError('only the fixed literal NUL request and synthetic bytes permitted')
 value['open_attempted']=True;handle,error=api.open(path);value['errors']['open']=error
 if type(handle)is not int or handle in [0,-1,0xFFFFFFFF,0xFFFFFFFFFFFFFFFF]:return value
 value['handle_valid']=True
 try:
  kind,error=api.filetype(handle);value['filetype']=kind;value['errors']['filetype']=error
  if type(kind)is int and kind==2:
   value['write_attempted']=True;ok,count,error=api.write(handle,payload);value.update(write_ok=ok,bytes_written=count);value['errors']['write']=error
 finally:
  value['close_attempted']=True;ok,error=api.close(handle);value['close_ok']=ok;value['errors']['close']=error
 value['ready']=value['handle_valid'] and type(value['filetype'])is int and value['filetype']==2 and value['write_ok']is True and type(value['bytes_written'])is int and value['bytes_written']==19 and value['close_ok']is True;return value
