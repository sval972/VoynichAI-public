"""Windows process memory counters; no disk discovery or external writes."""
import ctypes
from ctypes import wintypes

class MemoryCounters(ctypes.Structure):
    _fields_=[('cb',wintypes.DWORD),('PageFaultCount',wintypes.DWORD),('PeakWorkingSetSize',ctypes.c_size_t),('WorkingSetSize',ctypes.c_size_t),('QuotaPeakPagedPoolUsage',ctypes.c_size_t),('QuotaPagedPoolUsage',ctypes.c_size_t),('QuotaPeakNonPagedPoolUsage',ctypes.c_size_t),('QuotaNonPagedPoolUsage',ctypes.c_size_t),('PagefileUsage',ctypes.c_size_t),('PeakPagefileUsage',ctypes.c_size_t),('PrivateUsage',ctypes.c_size_t)]

def memory():
    kernel=ctypes.WinDLL('kernel32',use_last_error=True);psapi=ctypes.WinDLL('psapi',use_last_error=True)
    kernel.GetCurrentProcess.restype=wintypes.HANDLE
    psapi.GetProcessMemoryInfo.argtypes=[wintypes.HANDLE,ctypes.POINTER(MemoryCounters),wintypes.DWORD];psapi.GetProcessMemoryInfo.restype=wintypes.BOOL
    result=MemoryCounters();result.cb=ctypes.sizeof(result)
    if not psapi.GetProcessMemoryInfo(kernel.GetCurrentProcess(),ctypes.byref(result),result.cb):raise ctypes.WinError(ctypes.get_last_error())
    return dict(peak_working_set_bytes=int(result.PeakWorkingSetSize),working_set_bytes=int(result.WorkingSetSize),private_bytes=int(result.PrivateUsage),peak_pagefile_bytes=int(result.PeakPagefileUsage),method='GetProcessMemoryInfo current worker')
