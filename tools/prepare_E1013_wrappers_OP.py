from pathlib import Path
R=Path(__file__).resolve().parents[1]
for name,method in [('freeze_E1013','freeze'),('issue_E1013_launch','launch'),('prepare_E1013_reading','prepare'),('record_E1013_reading','record'),('close_E1013','close')]:
 (R/'tools'/(name+'.py')).open('x',encoding='utf8',newline='\n').write("from pathlib import Path\nimport sys\nR=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))\nfrom tools.E1013_lifecycle import "+method+'\n'+method+'()\n')
print('Fixed E1013 lifecycle entry points created.')
