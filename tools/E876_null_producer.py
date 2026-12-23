import hashlib
def classify(raw,count,error,cap=1024):
 value=dict(return_chars=count,last_error=error,buffer_bytes=len(raw),buffer_SHA256=hashlib.sha256(raw).hexdigest(),reply_valid=False,targets=[],mapping_exact=False)
 if type(count)is not int or type(cap)is not int or not 0<cap<=1024 or not 0<count<=cap or len(raw)!=2*cap:return value
 try:
  text=raw[:count*2].decode('utf-16-le',errors='strict')
  if not text.endswith('\x00'):return value
  targets=text.rstrip('\x00').split('\x00')
  if not targets or any(not t for t in targets):return value
 except UnicodeError:return value
 value.update(reply_valid=True,targets=targets,mapping_exact=targets==['\\Device\\Null']);return value
def query():
 import os,ctypes
 from ctypes import wintypes as w
 if os.name!='nt' or ctypes.sizeof(ctypes.c_wchar)!=2:raise ValueError('Windows UTF16 WCHAR required')
 dll=ctypes.WinDLL('kernel32',use_last_error=True);fn=dll.QueryDosDeviceW;fn.argtypes=[w.LPCWSTR,w.LPWSTR,w.DWORD];fn.restype=w.DWORD;buffer=ctypes.create_unicode_buffer(1024);ctypes.set_last_error(0);count=int(fn('NUL',buffer,1024));error=ctypes.get_last_error();raw=ctypes.string_at(ctypes.addressof(buffer),2048);return raw,count,error
