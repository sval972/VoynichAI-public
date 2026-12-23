from pathlib import Path
R=Path(__file__).resolve().parents[1]
for name,fn in [('freeze_E1040','freeze'),('issue_E1040_launch','launch'),('prepare_E1040_reading','prepare'),('record_E1040_reading','record'),('close_E1040','close')]:
 s='from pathlib import Path\nimport sys\nsys.path.insert(0,str(Path(__file__).resolve().parents[1]))\nfrom tools.E1040_lifecycle import '+fn+'\n'+fn+'()\n';(R/('tools/'+name+'.py')).open('x',encoding='utf8',newline='\n').write(s)
print('E1040 scoped wrappers prepared; no actual source geometry.')
