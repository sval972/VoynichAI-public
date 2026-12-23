from pathlib import Path
R=Path(__file__).resolve().parents[1]
for name,method in [('freeze_E1016','freeze'),('issue_E1016_launch','launch'),('prepare_E1016_reading','prepare'),('record_E1016_reading','record'),('close_E1016','close')]:
 (R/'tools'/(name+'.py')).open('x',encoding='utf8',newline='\n').write("from pathlib import Path\nimport sys\nR=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))\nfrom tools.E1016_lifecycle import "+method+'\n'+method+'()\n')
print('Fixed E1016 byte-only lifecycle entry points created.')
