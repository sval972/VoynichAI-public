from pathlib import Path
R=Path(__file__).resolve().parents[1]
s=(R/'tools/freeze_LR156.py').read_text(encoding='utf8').replace('LR156','LR158').replace('LR158_BOTANICAL_WEIGHT_REPOSITORY_METADATA_PROTOCOL','LR158_PINNED_WEIGHT_FILE_METADATA_PROTOCOL').replace("len(q['actual_staged_driver_cases'])==7","len(q['actual_staged_driver_cases'])==6")
s=s.replace('import sys,ast,hashlib,json,subprocess,ssl,http.client,urllib.request,_ssl,_hashlib','import sys,ast,hashlib,json,subprocess,ssl,http.client,urllib.request,_ssl,_hashlib,shutil')
s=s.replace('files=[Path(sys.executable)]','files=[Path(sys.executable),Path(shutil.which("git"))]')
needle='for p in paths:\n'
addition="paths += ['tools/inventory_bioclip_local_software_OP.py','reports/BIOCLIP_LOCAL_SOFTWARE_INVENTORY_NOTE.md','logs/storage_resume_2026_10_03/OP_bioclip_software_inventory_v1.log','logs/storage_resume_2026_10_03/OP_bioclip_software_inventory_v1_guard.json']\npaths += [p.relative_to(R).as_posix() for p in (R/'results/operations/bioclip_software_inventory_20261019').rglob('*') if p.is_file()]\n"
s=s.replace(needle,addition+needle)
with (R/'tools/freeze_LR158.py').open('x',encoding='utf8',newline='\n') as f:f.write(s)
s=(R/'tools/audit_LR156.py').read_text(encoding='utf8').replace('LR156','LR158')
with (R/'tools/audit_LR158.py').open('x',encoding='utf8',newline='\n') as f:f.write(s)
