from pathlib import Path
R=Path(__file__).resolve().parents[1]
for name,fn in [('freeze','freeze'),('launch','launch'),('actual','actual'),('prepare_reading','prepare'),('record_reading','record'),('close','close')]:
 (R/'tools'/('OP010_'+name+'_OP.py')).open('x',encoding='utf8',newline='\n').write("from pathlib import Path\nimport sys\nR=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))\nfrom tools.OP010_lifecycle import "+fn+'\n'+fn+'()\n')
print('OP010 wrappers prepared.')
