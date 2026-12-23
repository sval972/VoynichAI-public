from pathlib import Path
R=Path(__file__).resolve().parents[1]
for method,name in [('freeze','freeze'),('launch','launch'),('prepare_view','view_prepare'),('validate_view','view_validate'),('record_view','view_record'),('actual','final'),('prepare','prepare'),('record','record')]:
    text="from pathlib import Path\nimport sys\nsys.path.insert(0,str(Path(__file__).resolve().parents[1]))\nfrom tools.E1070_lifecycle import "+method+'\n'+method+'()\n'
    with(R/('tools/run_E1070_'+name+'_OP.py')).open('x',encoding='utf8',newline='\n')as f:f.write(text)
print('E1070 fixed guarded entry points created; no actual pixels.')
