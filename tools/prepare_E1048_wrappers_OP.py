from pathlib import Path
R=Path(__file__).resolve().parents[1]
for stem,function in [('freeze','freeze'),('issue','launch'),('prepare','prepare'),('record','record'),('close','close')]:
 name={'freeze':'freeze_E1048.py','issue':'issue_E1048_launch.py','prepare':'prepare_E1048_reading.py','record':'record_E1048_reading.py','close':'close_E1048.py'}[stem]
 with(R/'tools'/name).open('x',encoding='utf8',newline='\n')as f:f.write("from pathlib import Path\nimport sys\nsys.path.insert(0,str(Path(__file__).resolve().parents[1]))\nfrom tools.E1048_lifecycle import "+function+'\n'+function+'()\n')
