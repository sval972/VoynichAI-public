import sys,hashlib,ctypes
from ctypes import wintypes
def runtime():
 import zlib,PIL,PIL.Image,PIL.PngImagePlugin,PIL._imaging
 zpath=getattr(zlib,'__file__',None)
 if zpath is None:
  assert zlib.__spec__.origin=='built-in' and hasattr(sys,'dllhandle')
  kernel=ctypes.WinDLL('kernel32',use_last_error=True);fn=kernel.GetModuleFileNameW;fn.argtypes=[wintypes.HMODULE,wintypes.LPWSTR,wintypes.DWORD];fn.restype=wintypes.DWORD;buffer=ctypes.create_unicode_buffer(32768);n=fn(wintypes.HMODULE(sys.dllhandle),buffer,len(buffer));assert 0<n<len(buffer);zpath=buffer.value
 paths={sys.executable,zpath,PIL.__file__,PIL.Image.__file__,PIL.PngImagePlugin.__file__,PIL._imaging.__file__}
 return [dict(path=p.replace('\\','/'),sha256=hashlib.sha256(open(p,'rb').read()).hexdigest()) for p in sorted(paths)]
