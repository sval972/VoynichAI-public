"""Retrospective health query; does not claim contemporaneous supervision."""
from pathlib import Path
from datetime import datetime,timezone
import subprocess,json
root=Path(__file__).resolve().parents[1]
start=json.loads((root/'logs/storage_resume_2026_10_03/E759_metadata01_v1_guard.json').read_text())['finished_utc']
query="""$ErrorActionPreference='Stop'; Import-Module ($env:windir+'/System32/WindowsPowerShell/v1.0/Modules/Microsoft.PowerShell.Diagnostics/Microsoft.PowerShell.Diagnostics.psd1') -ErrorAction Stop; try {$e=@(Get-WinEvent -FilterHashtable @{LogName='System';Id=154,140;StartTime=[datetime]'BASELINE'} -MaxEvents 1000 | Where-Object {$_.ProviderName -in @('disk','Microsoft-Windows-Ntfs','Ntfs')}); ConvertTo-Json -InputObject @($e | Select-Object TimeCreated,ProviderName,Id) -Depth 4} catch {if ($_.FullyQualifiedErrorId -like 'NoMatchingEventsFound*') {'[]'} else {Write-Error $_;exit 3}}""".replace('BASELINE',start)
p=subprocess.run(['powershell.exe','-NoProfile','-Command',query],cwd=root,capture_output=True,text=True,timeout=30)
events=json.loads(p.stdout) if p.returncode==0 else None
assert events is None or isinstance(events,list)
r=dict(utc=datetime.now(timezone.utc).isoformat(),interval_start_utc=start,query_returncode=p.returncode,storage_events=events,
       stdout=p.stdout,stderr=p.stderr,query_scope='System Disk154/NTFS140 since acquisition guard ended',
       retrospective_only=True,missing_contemporaneous_parse_guard=True,original_parse_rerun=False,
       protocol_deviation_not_repaired_by_later_check=True)
with (root/'results/E759/v1/parse_interval_storage_check.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(r));assert p.returncode==0 and events==[]
