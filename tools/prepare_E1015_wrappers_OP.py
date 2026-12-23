from pathlib import Path
R=Path(__file__).resolve().parents[1]
for name,method in [('freeze_E1015','freeze'),('issue_E1015_launch','launch'),('prepare_E1015_reading','prepare'),('record_E1015_reading','record'),('close_E1015','close')]:
 (R/'tools'/(name+'.py')).open('x',encoding='utf8',newline='\n').write("from pathlib import Path\nimport sys\nR=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))\nfrom tools.E1015_lifecycle import "+method+'\n'+method+'()\n')
print('Fixed E1015 metadata lifecycle entry points created.')
