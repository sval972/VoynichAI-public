from pathlib import Path
p=Path('tools/storage_worker_companion_v2.py');assert not p.exists()
s=Path('tools/storage_worker_companion_v1.py').read_text(encoding='utf-8')
s=s.replace('import ctypes,ctypes.wintypes as W,sys,subprocess,json,time,os','import ctypes,ctypes.wintypes as W,sys,subprocess,json,time,os,re')
s=s.replace("tag='OP001_existing_worker_companion_v1'","tag='OP001_existing_worker_companion_v2'")
s=s.replace("@\u002811056,23204\u0029","@(11056,23204,14040,10636)")
s=s.replace("    for r in rows:\n        pid=int(r['ProcessId']);parent,script=expected[pid];assert int(r['ParentProcessId'])==parent and script in r['CommandLine'].replace('\\\\','/') and str(ROOT).replace('\\\\','/') in r['CommandLine'].replace('\\\\','/'),r", "    inventory_by_pid={int(r['ProcessId']):r for r in rows}\n    def canonical(s):return re.sub('/+','/',s.replace('\\\\','/')).lower()\n    for r in rows:\n        pid=int(r['ProcessId'])\n        if pid not in expected:continue\n        parent,script=expected[pid];parent_row=inventory_by_pid.get(parent);assert parent_row is not None\n        assert int(r['ParentProcessId'])==parent and canonical(r['CommandLine']).rstrip().endswith(canonical(script)) and canonical(str(ROOT)) in canonical(parent_row['CommandLine']) and canonical(script) in canonical(parent_row['CommandLine']),r")
assert 'def canonical' in s and "tag='OP001_existing_worker_companion_v2'" in s
p.write_text(s,encoding='utf-8');print(dict(prepared=p.as_posix()))
