from pathlib import Path
R=Path(__file__).resolve().parents[1]
for name,call in [('freeze_E1061','freeze'),('issue_E1061_launch','launch'),('run_E1061','actual'),('prepare_E1061_reading','prepare'),('record_E1061_reading','record'),('close_E1061','close')]:
 module='E1061_finish'if call=='close'else'E1061_lifecycle';(R/('tools/'+name+'.py')).open('x',encoding='utf8',newline='\n').write('from pathlib import Path\nimport sys\nsys.path.insert(0,str(Path(__file__).resolve().parents[1]))\nfrom tools.'+module+' import '+call+'\n'+call+'()\n')
print('E1061 bounded lifecycle entrypoints prepared.')
