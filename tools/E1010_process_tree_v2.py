"""Win32 snapshot/handle cleanup restricted to one live owned process tree."""
from pathlib import Path
import subprocess,ctypes,json,time,os
from ctypes import wintypes
R=Path(__file__).resolve().parents[1]
class Entry(ctypes.Structure):
 _fields_=[('dwSize',wintypes.DWORD),('cntUsage',wintypes.DWORD),('th32ProcessID',wintypes.DWORD),('th32DefaultHeapID',ctypes.c_size_t),('th32ModuleID',wintypes.DWORD),('cntThreads',wintypes.DWORD),('th32ParentProcessID',wintypes.DWORD),('pcPriClassBase',wintypes.LONG),('dwFlags',wintypes.DWORD),('szExeFile',wintypes.WCHAR*260)]
def kernel():
 if os.name!='nt':raise RuntimeError('Windows process lifecycle only')
 k=ctypes.WinDLL('kernel32',use_last_error=True)
 specs=[('CreateToolhelp32Snapshot',[wintypes.DWORD,wintypes.DWORD],wintypes.HANDLE),('Process32FirstW',[wintypes.HANDLE,ctypes.POINTER(Entry)],wintypes.BOOL),('Process32NextW',[wintypes.HANDLE,ctypes.POINTER(Entry)],wintypes.BOOL),('OpenProcess',[wintypes.DWORD,wintypes.BOOL,wintypes.DWORD],wintypes.HANDLE),('WaitForSingleObject',[wintypes.HANDLE,wintypes.DWORD],wintypes.DWORD),('TerminateProcess',[wintypes.HANDLE,wintypes.UINT],wintypes.BOOL),('CloseHandle',[wintypes.HANDLE],wintypes.BOOL)]
 for name,args,result in specs:getattr(k,name).argtypes=args;getattr(k,name).restype=result
 return k
def snapshot(k):
 handle=k.CreateToolhelp32Snapshot(2,0)
 if handle==ctypes.c_void_p(-1).value:raise ctypes.WinError(ctypes.get_last_error())
 rows={}
 try:
  e=Entry();e.dwSize=ctypes.sizeof(e)
  if not k.Process32FirstW(handle,ctypes.byref(e)):raise ctypes.WinError(ctypes.get_last_error())
  while True:
   rows[int(e.th32ProcessID)]=(int(e.th32ParentProcessID),str(e.szExeFile))
   if len(rows)>65536:raise RuntimeError('Process snapshot bound')
   if not k.Process32NextW(handle,ctypes.byref(e)):
    if ctypes.get_last_error()!=18:raise ctypes.WinError(ctypes.get_last_error())
    break
  return rows
 finally:k.CloseHandle(handle)
def is_running(pid):
 if type(pid)is not int or pid<=0:raise ValueError('owned PID')
 k=kernel();handle=k.OpenProcess(0x00100000|0x1000,False,pid)
 if not handle:
  error=ctypes.get_last_error()
  if error==87:return False
  raise ctypes.WinError(error)
 try:
  state=k.WaitForSingleObject(handle,0)
  if state==0:return False
  if state==258:return True
  raise ctypes.WinError(ctypes.get_last_error())
 finally:k.CloseHandle(handle)
def stop_tree(process,stem):
 if not isinstance(process,subprocess.Popen)or type(process.pid)is not int or process.pid<=0:raise ValueError('live caller-owned process object')
 stem=Path(stem).resolve();output=Path(str(stem)+'.json')
 if not stem.is_relative_to(R)or output.exists():raise ValueError('exclusive project cleanup record')
 if process.poll()is not None:return dict(status='ALREADY_ENDED',root_pid=process.pid,returncode=process.returncode,tree_command_executed=False)
 k=kernel();rows=snapshot(k);root=process.pid
 if root not in rows:raise RuntimeError('Owned root missing from complete snapshot')
 depths={root:0};changed=True
 while changed:
  changed=False
  for pid,(parent,name)in rows.items():
   if pid not in depths and parent in depths:depths[pid]=depths[parent]+1;changed=True
  if len(depths)>1024:raise RuntimeError('Owned descendant bound')
 handles={};records=[];failure=None
 try:
  for pid in sorted(depths):
   handle=k.OpenProcess(1|0x00100000|0x1000,False,pid)
   if not handle:
    err=ctypes.get_last_error()
    if err==87:records.append(dict(pid=pid,parent_pid=rows[pid][0],depth=depths[pid],status='ALREADY_ABSENT'));continue
    raise ctypes.WinError(err)
   handles[pid]=handle
  confirmation=snapshot(k)
  for pid,handle in handles.items():
   if k.WaitForSingleObject(handle,0)==0:continue
   if pid not in confirmation or confirmation[pid][0]!=rows[pid][0]:raise RuntimeError('Owned tree identity changed before termination')
  deadline=time.monotonic()+10
  for pid in sorted(handles,key=lambda p:depths[p],reverse=True):
   handle=handles[pid];before=k.WaitForSingleObject(handle,0)
   if before==258:
    if not k.TerminateProcess(handle,1):raise ctypes.WinError(ctypes.get_last_error())
   elif before!=0:raise ctypes.WinError(ctypes.get_last_error())
   remaining=max(0,int((deadline-time.monotonic())*1000));state=k.WaitForSingleObject(handle,remaining)
   if state!=0:raise RuntimeError('Owned process handle did not signal within cleanup bound')
   records.append(dict(pid=pid,parent_pid=rows[pid][0],depth=depths[pid],status='MEASURED_ENDED',termination_requested=before==258))
  process.wait(timeout=2)
 except BaseException as error:failure=dict(type=type(error).__name__,message=str(error));raise
 finally:
  for handle in handles.values():k.CloseHandle(handle)
  record=dict(status='OWNED_SNAPSHOT_TREE_TERMINATED'if failure is None else'NOT_CERTIFIED',root_pid=root,root_ended=process.poll()is not None,owned_snapshot_processes=len(depths),owned_process_receipts=records,error=failure,unrelated_snapshot_entries_not_retained=True,source_data_read=False,termination_backend='Win32 Toolhelp snapshot and individually held process handles')
  with output.open('x',encoding='utf8')as f:json.dump(record,f,indent=2,ensure_ascii=True);f.write('\n')
 return record
