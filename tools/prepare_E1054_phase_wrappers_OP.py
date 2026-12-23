from pathlib import Path
R=Path(__file__).resolve().parents[1]
for name,fn in [('freeze','freeze'),('issue_launch','launch'),('final','actual'),('prepare_reading','prepare'),('record_reading','record')]:
 text="from pathlib import Path\nimport sys\nR=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))\nfrom tools.E1054_lifecycle import "+fn+"\n"+fn+"()\n"
 (R/'tools'/('E1054_'+name+'_OP.py')).open('x',encoding='utf8',newline='\n').write(text)
print('E1054 phase wrappers prepared.')
