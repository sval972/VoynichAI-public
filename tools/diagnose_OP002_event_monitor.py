import subprocess,os,json
from pathlib import Path
from datetime import datetime,timezone
root=Path.cwd();record=root/'logs/OP002_event_monitor_diagnostic.json';assert not record.exists()
commands=["$PSVersionTable.PSVersion.ToString(); Get-Module -ListAvailable Microsoft.PowerShell.Diagnostics | Select-Object Path | ConvertTo-Json", "Import-Module ($env:windir+'/System32/WindowsPowerShell/v1.0/Modules/Microsoft.PowerShell.Diagnostics/Microsoft.PowerShell.Diagnostics.psd1') -ErrorAction Stop; (Get-Module Microsoft.PowerShell.Diagnostics).Path; try {Get-WinEvent -FilterHashtable @{LogName='System';Id=154,140;StartTime=(Get-Date).AddMinutes(-20)} -MaxEvents 10 -ErrorAction Stop} catch {if ($_.FullyQualifiedErrorId -like 'NoMatchingEventsFound*') {'NO_EVENTS'} else {throw}}"]
rows=[]
for cmd in commands:
    p=subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-Command',cmd],capture_output=True,text=True,timeout=15)
    rows.append(dict(command=cmd,returncode=p.returncode,stdout=p.stdout,stderr=p.stderr))
record.write_text(json.dumps(dict(utc=datetime.now(timezone.utc).isoformat(),PSModulePath=os.environ.get('PSModulePath'),checks=rows),indent=2)+'\n',encoding='utf-8')
print(json.dumps(rows,indent=2))
