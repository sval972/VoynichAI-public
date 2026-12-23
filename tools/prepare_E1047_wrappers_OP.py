from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1]
for filename,module,fn in [('freeze_E1047.py','lifecycle','freeze'),('issue_E1047_launch.py','lifecycle','launch'),('prepare_E1047_reading.py','lifecycle','prepare'),('record_E1047_reading.py','lifecycle','record'),('prepare_E1047_source_view.py','source_view','prepare'),('record_E1047_source_view.py','source_view','record'),('final_E1047.py','finish','final'),('close_E1047.py','lifecycle','close')]:
 text='from pathlib import Path\nimport sys\nsys.path.insert(0,str(Path(__file__).resolve().parents[1]))\nfrom tools.E1047_'+module+' import '+fn+'\n'+fn+'()\n';ast.parse(text);(R/('tools/'+filename)).open('x',encoding='utf8',newline='\n').write(text)
print('E1047 explicit stage wrappers prepared; source guard/decoding not run.')
