from pathlib import Path
R=Path(__file__).resolve().parents[1]
for name,method in [('freeze_E1012','freeze'),('issue_E1012_launch','launch'),('prepare_E1012_reading','prepare'),('record_E1012_reading','record'),('close_E1012','close')]:
 (R/'tools'/(name+'.py')).open('x',encoding='utf8',newline='\n').write("from pathlib import Path\nimport sys\nR=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))\nfrom tools.E1012_lifecycle import "+method+'\n'+method+'()\n')
print('Fixed E1012 lifecycle entry points created.')
