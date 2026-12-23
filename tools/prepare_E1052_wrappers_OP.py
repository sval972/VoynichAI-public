from pathlib import Path
R=Path(__file__).resolve().parents[1]
for name,module,function in [('freeze_E1052.py','lifecycle','freeze'),('issue_E1052_launch.py','lifecycle','launch'),('prepare_E1052_reading.py','lifecycle','prepare'),('record_E1052_reading.py','lifecycle','record'),('close_E1052.py','lifecycle','close'),('authorize_E1052_call.py','capture','authorize'),('verify_E1052_capture_ready_OP.py','capture','ready'),('receipt_E1052_capture_OP.py','capture','receipt')]:
 with(R/'tools'/name).open('x',encoding='utf8',newline='\n')as f:f.write("from pathlib import Path\nimport sys\nsys.path.insert(0,str(Path(__file__).resolve().parents[1]))\nfrom tools.E1052_"+module+' import '+function+'\n'+function+'()\n')
