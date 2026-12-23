from pathlib import Path
R=Path(__file__).resolve().parents[1]
for name,call in [('freeze_E1062','freeze'),('issue_E1062_launch','launch'),('run_E1062','actual'),('prepare_E1062_reading','prepare'),('record_E1062_reading','record'),('close_E1062','close')]:
 module='E1062_finish'if call=='close'else'E1062_lifecycle';(R/('tools/'+name+'.py')).open('x',encoding='utf8',newline='\n').write('from pathlib import Path\nimport sys\nsys.path.insert(0,str(Path(__file__).resolve().parents[1]))\nfrom tools.'+module+' import '+call+'\n'+call+'()\n')
print('E1062 bounded lifecycle entrypoints prepared.')
