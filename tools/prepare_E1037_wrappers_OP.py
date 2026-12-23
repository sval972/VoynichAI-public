from pathlib import Path
R=Path(__file__).resolve().parents[1]
for name,fn in [('freeze_E1037','freeze'),('issue_E1037_launch','launch'),('prepare_E1037_reading','prepare'),('record_E1037_reading','record'),('close_E1037','close')]:
 s='from pathlib import Path\nimport sys\nsys.path.insert(0,str(Path(__file__).resolve().parents[1]))\nfrom tools.E1037_lifecycle import '+fn+'\n'+fn+'()\n';(R/('tools/'+name+'.py')).open('x',encoding='utf8',newline='\n').write(s)
print('E1037 scoped wrappers prepared; no actual member opens.')
