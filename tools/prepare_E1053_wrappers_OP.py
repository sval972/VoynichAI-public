from pathlib import Path
R=Path(__file__).resolve().parents[1]
for name,func in [('freeze_E1053.py','freeze'),('issue_E1053_launch.py','launch'),('prepare_E1053_reading.py','prepare'),('record_E1053_reading.py','record'),('close_E1053.py','close')]:
 with(R/'tools'/name).open('x',encoding='utf8',newline='\n')as f:f.write("from pathlib import Path\nimport sys\nsys.path.insert(0,str(Path(__file__).resolve().parents[1]))\nfrom tools.E1053_lifecycle import "+func+'\n'+func+'()\n')
