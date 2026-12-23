from pathlib import Path
R=Path(__file__).resolve().parents[1]
for name,method in [('freeze_E1011','freeze'),('issue_E1011_launch','launch'),('prepare_E1011_reading','prepare'),('record_E1011_reading','record'),('close_E1011','close')]:
 source="from pathlib import Path\nimport sys\nR=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))\nfrom tools.E1011_lifecycle import "+method+'\n'+method+'()\n'
 (R/'tools'/(name+'.py')).open('x',encoding='utf8',newline='\n').write(source)
print('Fixed E1011 lifecycle entry points prepared.')
