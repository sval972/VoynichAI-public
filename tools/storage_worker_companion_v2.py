"""Monitor known existing worker handles; never kill by a later reused PID."""
from pathlib import Path
from datetime import datetime,timezone
import ctypes,ctypes.wintypes as W,sys,subprocess,json,time,os,re
ROOT=Path.cwd();O=ROOT/'logs/storage_resume_2026_10_03';tag='OP001_existing_worker_companion_v2';record=O/(tag+'_guard.json');assert not record.exists()
expected={11056:(14040,'tools/run_E236_normalized_unknown_key.py'),23204:(10636,'tools/run_E240_three_cycle_neighborhood.py')};baseline='2026-10-04T15:09:52.554305+00:00'
kernel=ctypes.WinDLL('kernel32',use_last_error=True);kernel.OpenProcess.argtypes=[W.DWORD,W.BOOL,W.DWORD];kernel.OpenProcess.restype=W.HANDLE;kernel.WaitForSingleObject.argtypes=[W.HANDLE,W.DWORD];kernel.WaitForSingleObject.restype=W.DWORD;kernel.TerminateProcess.argtypes=[W.HANDLE,W.UINT];kernel.TerminateProcess.restype=W.BOOL;kernel.CloseHandle.argtypes=[W.HANDLE];kernel.CloseHandle.restype=W.BOOL
query="""$ErrorActionPreference='Stop';try {$e=@(Get-WinEvent -FilterHashtable @{LogName='System';Id=154,140;StartTime=[datetime]'BASELINE'} -MaxEvents 100 | Where-Object {$_.ProviderName -in @('disk','Microsoft-Windows-Ntfs','Ntfs')});ConvertTo-Json -InputObject @($e | Select-Object TimeCreated,ProviderName,Id,Message) -Depth4} catch {if ($_.FullyQualifiedErrorId -like 'NoMatchingEventsFound*') {'[]'} else {Write-Error $_;exit3}}""".replace('-Depth4','-Depth 4').replace('exit3','exit 3').replace('BASELINE',baseline)
handles={};events=[];reason=None;start=time.perf_counter();lastupdate=start;checks=0
try:
    inventory=subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-Command',"Get-CimInstance Win32_Process | Where-Object {$_.ProcessId -in @(11056,23204,14040,10636)} | Select-Object ProcessId,ParentProcessId,CommandLine | ConvertTo-Json -Depth 3"],capture_output=True,text=True,timeout=15,check=True)
    rows=json.loads(inventory.stdout) if inventory.stdout.strip() else [];rows=[rows] if isinstance(rows,dict) else rows
    inventory_by_pid={int(r['ProcessId']):r for r in rows}
    def canonical(s):return re.sub('/+','/',s.replace('\\','/')).lower()
    for r in rows:
        pid=int(r['ProcessId'])
        if pid not in expected:continue
        parent,script=expected[pid];parent_row=inventory_by_pid.get(parent);assert parent_row is not None
        assert int(r['ParentProcessId'])==parent and canonical(r['CommandLine']).rstrip().endswith(canonical(script)) and canonical(str(ROOT)) in canonical(parent_row['CommandLine']) and canonical(script) in canonical(parent_row['CommandLine']),r
        h=kernel.OpenProcess(0x00100000|0x0001,False,pid)
        if h:handles[pid]=h
    print(json.dumps(dict(active_computation_pids=list(handles),baseline_utc=baseline,storage_poll_seconds=20)),flush=True)
    while any(kernel.WaitForSingleObject(h,0)==258 for h in handles.values()):
        q=subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-Command',query],capture_output=True,text=True,timeout=15);checks+=1
        if q.returncode:raise RuntimeError('storage_monitor_failed: '+q.stderr[-1000:])
        events=json.loads(q.stdout)
        if events:reason='new_storage_event';break
        time.sleep(20)
        if time.perf_counter()-lastupdate>=60:lastupdate=time.perf_counter();print(json.dumps(dict(companion_active=True,seconds=time.perf_counter()-start,checks=checks)),flush=True)
except BaseException as e:reason='companion_failure: '+repr(e)
finally:
    terminated=[]
    if reason:
        for pid,h in handles.items():
            if kernel.WaitForSingleObject(h,0)==258:
                if not kernel.TerminateProcess(h,1):raise ctypes.WinError(ctypes.get_last_error())
                terminated.append(pid);kernel.WaitForSingleObject(h,20000)
    for h in handles.values():kernel.CloseHandle(h)
    r=dict(started_utc=baseline,finished_utc=datetime.now(timezone.utc).isoformat(),worker_returncode=0 if reason is None else 1,stop_reason=reason,storage_events=events,seconds=time.perf_counter()-start,known_actual_worker_pids=list(handles),terminated_actual_workers=terminated,checks=checks,held_handles_prevent_pid_reuse=True)
    record.write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8');print(json.dumps(r),flush=True)
if reason:sys.exit(1)
