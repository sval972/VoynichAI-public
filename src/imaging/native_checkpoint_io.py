"""Verified checkpoint write with direct Windows file handle and native flush."""
from pathlib import Path
import io,os,hashlib,zipfile,ctypes
from ctypes import wintypes
import numpy as np

def native_write_new(path,data):
 if os.name!='nt':raise RuntimeError('This execution amendment is Windows-only')
 if not isinstance(data,bytes) or not 1<=len(data)<=100000000:raise ValueError('Bounded immutable archive bytes required')
 k=ctypes.WinDLL('kernel32',use_last_error=True)
 k.CreateFileW.argtypes=[wintypes.LPCWSTR,wintypes.DWORD,wintypes.DWORD,wintypes.LPVOID,wintypes.DWORD,wintypes.DWORD,wintypes.HANDLE];k.CreateFileW.restype=wintypes.HANDLE
 k.WriteFile.argtypes=[wintypes.HANDLE,wintypes.LPCVOID,wintypes.DWORD,ctypes.POINTER(wintypes.DWORD),wintypes.LPVOID];k.WriteFile.restype=wintypes.BOOL
 k.FlushFileBuffers.argtypes=[wintypes.HANDLE];k.FlushFileBuffers.restype=wintypes.BOOL
 k.CloseHandle.argtypes=[wintypes.HANDLE];k.CloseHandle.restype=wintypes.BOOL
 handle=k.CreateFileW(str(Path(path).resolve()),0x40000000,0,None,1,0x80000080,None)
 if handle==ctypes.c_void_p(-1).value:raise ctypes.WinError(ctypes.get_last_error())
 try:
  buf=ctypes.create_string_buffer(data);written=wintypes.DWORD()
  if not k.WriteFile(handle,buf,len(data),ctypes.byref(written),None):raise ctypes.WinError(ctypes.get_last_error())
  if written.value!=len(data):raise OSError('Short native checkpoint write')
  if not k.FlushFileBuffers(handle):raise ctypes.WinError(ctypes.get_last_error())
 finally:
  if not k.CloseHandle(handle):raise ctypes.WinError(ctypes.get_last_error())
 return dict(bytes=len(data),native_flush_completed=True,write_through_flag=True)

def native_verified_npz(path,arrays):
 path=Path(path);tmp=path.with_name(path.name+'.pending');assert not path.exists() and not tmp.exists();path.parent.mkdir(parents=True,exist_ok=True)
 if not arrays or any(not isinstance(k,str) or not k.replace('_','').isalnum() for k in arrays):raise ValueError('Literal nonempty array keys required')
 buf=io.BytesIO();np.savez_compressed(buf,**arrays);data=buf.getvalue();expected=hashlib.sha256(data).hexdigest()
 with zipfile.ZipFile(io.BytesIO(data)) as z:
  if z.testzip() is not None:raise ValueError('In-memory archive CRC failed')
 with np.load(io.BytesIO(data),allow_pickle=False) as z:
  if set(z.files)!=set(arrays) or any(not np.array_equal(z[k],arrays[k],equal_nan=True) for k in arrays):raise ValueError('In-memory array roundtrip failed')
 result=native_write_new(tmp,data)
 if hashlib.sha256(tmp.read_bytes()).hexdigest()!=expected:raise OSError('Written native checkpoint hash differs')
 os.replace(tmp,path)
 if hashlib.sha256(path.read_bytes()).hexdigest()!=expected:raise OSError('Renamed native checkpoint hash differs')
 return dict(**result,sha256=expected)
