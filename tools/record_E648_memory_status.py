"""Read-only resource telemetry for the authorized local control run."""
from pathlib import Path
import sys,ctypes
from datetime import datetime,timezone
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump
class Status(ctypes.Structure):
    _fields_=[('dwLength',ctypes.c_ulong),('dwMemoryLoad',ctypes.c_ulong)]+[(n,ctypes.c_ulonglong) for n in ['ullTotalPhys','ullAvailPhys','ullTotalPageFile','ullAvailPageFile','ullTotalVirtual','ullAvailVirtual','ullAvailExtendedVirtual']]
s=Status();s.dwLength=ctypes.sizeof(s);assert ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(s))
r=dict(utc=datetime.now(timezone.utc).isoformat(),total_physical=s.ullTotalPhys,available_physical=s.ullAvailPhys,load_percent=s.dwMemoryLoad,read_only_memory_telemetry=True)
p=Path('logs/E648_memory_status_'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'.json');assert not p.exists();dump(p,r);print(r)
