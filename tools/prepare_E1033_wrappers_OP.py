from pathlib import Path
R=Path(__file__).resolve().parents[1]
for filename,function in [('freeze_E1033.py','freeze'),('issue_E1033_launch.py','launch'),('prepare_E1033_reading.py','prepare'),('record_E1033_reading.py','record'),('close_E1033.py','close')]:
 s="from pathlib import Path\nimport sys\nsys.path.insert(0,str(Path(__file__).resolve().parents[1]))\nfrom tools.E1033_lifecycle import "+function+'\n'+function+'()\n'
 with(R/'tools'/filename).open('x',encoding='utf8',newline='\n')as f:f.write(s)
print('E1033 operational wrappers prepared; no actual prefix scan or external access.')
