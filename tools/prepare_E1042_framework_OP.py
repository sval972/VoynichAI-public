from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
for name in ['io','data','driver','worker','audit','lifecycle','owned']:
 old=(R/('tools/E1040_'+name+'.py')).read_text();new=old.replace('E1040','E1042');(R/('tools/E1042_'+name+'.py')).open('x',encoding='utf8',newline='\n').write(new)
for file,method in [('freeze_E1042.py','freeze'),('issue_E1042_launch.py','launch'),('prepare_E1042_reading.py','prepare'),('record_E1042_reading.py','record'),('close_E1042.py','close')]:
 (R/('tools/'+file)).open('x',encoding='utf8',newline='\n').write('from pathlib import Path\nimport sys\nsys.path.insert(0,str(Path(__file__).resolve().parents[1]))\nfrom tools.E1042_lifecycle import '+method+'\n'+method+'()\n')
print('E1042 initial owned framework copied; source run still absent; semantic replacements required before qualification.')
